import assert from 'node:assert/strict';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { setTimeout as sleep } from 'node:timers/promises';
import { createRequire } from 'node:module';

const identity = { pluginName: 'Nagi v29 Tracking Test', pluginDeveloper: 'Nagi Local QA' };
const modelFile = 'nagi-v29-sdk50.model3.json';
const outputs = {
  FaceAngleX: 'ParamAngleX', FaceAngleY: 'ParamAngleY', FaceAngleZ: 'ParamAngleZ',
  EyeOpenLeft: 'ParamEyeLOpen', EyeOpenRight: 'ParamEyeROpen',
  EyeRightX: 'ParamEyeBallX', EyeRightY: 'ParamEyeBallY',
  MouthSmile: 'ParamMouthSmile', MouthOpen: 'ParamMouthOpenY',
};
const neutral = {
  FaceAngleX: 0, FaceAngleY: 0, FaceAngleZ: 0,
  EyeOpenLeft: 1, EyeOpenRight: 1, EyeRightX: 0, EyeRightY: 0, MouthSmile: 0, MouthOpen: 0,
};
const inputNames = Object.keys(outputs);
const outputNames = Object.values(outputs);
const plannedFramesPerSecond = 30;

function buildPhases() {
  const phases = [{ name: 'neutral', frames: 30, input: neutral }];
  function add(name, changes, frames = 24, startingPose = neutral) {
    phases.push({ name, frames, input: { ...startingPose, ...changes } });
  }
  for (const [axis, values] of [['X', [-8, 8, -30, 30]], ['Y', [-8, 8]], ['Z', [-8, 8]]]) {
    for (const angle of values) {
      add('face_' + axis + '_' + angle, { ['FaceAngle' + axis]: angle });
      add('return_' + axis + '_' + angle, {});
    }
  }
  for (const [eye, changes] of [
    ['both', { EyeOpenLeft: 0, EyeOpenRight: 0 }],
    ['left', { EyeOpenLeft: 0 }],
    ['right', { EyeOpenRight: 0 }],
  ]) {
    add('blink_' + eye, changes, 5);
    add('reopen_' + eye, {});
    add('closed_' + eye, changes);
    add('return_eyes_' + eye, {});
  }
  add('half_open_eyes', { EyeOpenLeft: 0.26, EyeOpenRight: 0.26 });
  add('return_half_open_eyes', {});
  for (const direction of ['X', 'Y']) {
    for (const value of [-0.75, 0.75]) {
      add('gaze_' + direction + '_' + value, { ['EyeRight' + direction]: value });
      add('return_gaze_' + direction + '_' + value, {});
    }
  }
  for (const smile of [0, 0.7]) {
    const pose = { ...neutral, MouthSmile: smile };
    add('mouth_closed_smile_' + smile, {}, 24, pose);
    add('mouth_half_smile_' + smile, { MouthOpen: 0.24 }, 24, pose);
    add('mouth_full_smile_' + smile, { MouthOpen: 1 }, 24, pose);
    for (const [index, opening] of [0, 0.15, 0.45, 0.24, 0.6, 0.1, 0, 0.5, 0.15, 0].entries()) {
      add('speech_' + smile + '_' + index, { MouthOpen: opening }, 4, pose);
    }
    add('mouth_return_smile_' + smile, {}, 24, pose);
  }
  add('combined', { FaceAngleX: 8, FaceAngleZ: 6, EyeRightX: -0.45, MouthSmile: 0.7, MouthOpen: 0.3 });
  add('combined_blink', { FaceAngleX: 8, FaceAngleZ: 6, EyeRightX: -0.45, MouthSmile: 0.7, MouthOpen: 0.3, EyeOpenLeft: 0, EyeOpenRight: 0 }, 5);
  add('final_neutral', {}, 30);
  return phases;
}

async function connect(port) {
  const require = createRequire(import.meta.url);
  const WebSocketClient = require(process.env.NAGI_VTS_WS_MODULE || 'ws');
  const socket = new WebSocketClient('ws://localhost:' + port, { perMessageDeflate: false });
  socket.binaryType = 'arraybuffer';
  const pending = new Map();
  let nextId = 0;
  function failPending(message) {
    for (const request of pending.values()) request.complete(new Error(message));
  }
  socket.addEventListener('message', ({ data }) => {
    const payload = typeof data === 'string' ? data : new TextDecoder().decode(data);
    if (!payload.trim()) return;
    const message = JSON.parse(payload);
    const request = pending.get(message.requestID);
    if (!request) return;
    if (message.messageType === 'APIError') {
      request.complete(new Error(message.data.errorID + ': ' + message.data.message));
    } else if (message.messageType !== request.type.replace(/Request$/, 'Response')) {
      request.complete(new Error('Unexpected response: ' + message.messageType));
    } else {
      request.complete(null, { data: message.data, time: performance.now() });
    }
  });
  socket.addEventListener('close', () => failPending('VTube Studio disconnected.'));
  await new Promise((resolve, reject) => {
    const timeout = setTimeout(() => { socket.close(); reject(new Error('API connection timed out.')); }, 5000);
    socket.addEventListener('open', () => { clearTimeout(timeout); resolve(); }, { once: true });
    socket.addEventListener('error', () => { clearTimeout(timeout); reject(new Error('Cannot connect to VTube Studio on localhost:' + port)); }, { once: true });
  });
  return {
    request(type, data = {}, wait = 2000) {
      return new Promise((resolve, reject) => {
        const requestID = String(++nextId);
        const timeout = setTimeout(() => complete(new Error(type + ' timed out.')), wait);
        function complete(error, response) {
          clearTimeout(timeout);
          pending.delete(requestID);
          if (error) reject(error);
          else resolve(response);
        }
        pending.set(requestID, { type, complete });
        try {
          socket.send(JSON.stringify({
            apiName: 'VTubeStudioPublicAPI', apiVersion: '1.0', requestID, messageType: type, data,
          }));
        } catch (error) {
          complete(error);
        }
      });
    },
    close() { socket.close(); },
  };
}

const phases = buildPhases();
const [folder = 'nagi-v29-api-results', configFile] = process.argv.slice(2).filter(arg => !arg.startsWith('--'));
const count = Number(process.env.NAGI_VTS_REPEATS || 3);
const port = Number(process.env.NAGI_VTS_PORT || 8001);
assert(Number.isInteger(count) && count > 0);
assert(Number.isInteger(port) && port > 0 && port <= 65535);
await mkdir(folder, { recursive: true });
if (process.argv.includes('--dry-run')) {
  let frame = 0;
  const rows = phases.map(({ name, frames, input }) => {
    const row = [name, frame, frames, ...inputNames.map(key => input[key])];
    frame += frames;
    return row.join(',');
  });
  await writeFile(join(folder, 'planned-input.csv'), ['case,first_frame,frames,' + inputNames.join(','), ...rows, ''].join('\n'));
  console.log(phases.length + ' phases, ' + frame + ' samples per repetition, ' + count + ' repetitions.');
} else {
  assert(configFile, 'Usage: node test-vts-tracking.mjs <output-folder> <model.vtube.json>');
  const config = JSON.parse((await readFile(configFile, 'utf8')).replace(/^\uFEFF/, ''));
  assert(!config.FileReferences.IdleAnimation && !config.FileReferences.IdleAnimationWhenTrackingLost, 'Disable the idle motions before measuring face tracking.');
  const mapping = inputNames.map(key => {
    const match = config.ParameterSettings.find(row => row.Input === key && row.OutputLive2D === outputs[key]);
    assert(match && match.InputRangeUpper !== match.InputRangeLower, 'Invalid mapping: ' + key + ' → ' + outputs[key]);
    return match;
  });

  let api;
  if (process.argv.includes('--wait-for-api')) {
    console.log('Waiting for VTube Studio Plugin API to be enabled...');
    const deadline = performance.now() + 180000;
    while (!api) {
      try { api = await connect(port); }
      catch (error) {
        if (performance.now() >= deadline) throw error;
        await sleep(1500);
      }
    }
  } else {
    api = await connect(port);
  }

  function inject(input) {
    return api.request('InjectParameterDataRequest', {
      faceFound: true, mode: 'set',
      parameterValues: inputNames.map(id => ({ id, value: input[id] })),
    });
  }

  try {
    const { data: state } = await api.request('APIStateRequest');
    assert(state.active, 'VTube Studio Plugin API is disabled.');
    let authenticationToken = process.env.NAGI_VTS_TOKEN;
    if (!authenticationToken) {
      console.log('Waiting for VTube Studio to approve ' + identity.pluginName + '...');
      const { data: token } = await api.request('AuthenticationTokenRequest', identity, 180000);
      authenticationToken = token.authenticationToken;
    }
    const { data: session } = await api.request('AuthenticationRequest', {
      ...identity, authenticationToken,
    });
    assert(session.authenticated, 'VTube Studio did not approve the test client.');
    const { data: model } = await api.request('CurrentModelRequest');
    assert(model.modelLoaded && model.live2DModelName === modelFile, 'Select ' + modelFile + ' before running this test.');
    const { data: initial } = await api.request('Live2DParameterListRequest');
    const ranges = new Map(initial.parameters.map(row => [row.name, row]));
    for (const name of outputNames) assert(ranges.has(name), 'Missing model output ' + name);

    function expectedValues(input) {
      return mapping.map(row => {
        const ratio = (input[row.Input] - row.InputRangeLower) / (row.InputRangeUpper - row.InputRangeLower);
        const target = row.OutputRangeLower + ratio * (row.OutputRangeUpper - row.OutputRangeLower);
        const { min, max } = ranges.get(row.OutputLive2D);
        return Math.min(max, Math.max(min, target));
      });
    }

    const columns = [
      'run', 'case', 'case_frame', 'scheduled_ms', 'sent_ms', 'ack_ms', 'observed_ms',
      ...inputNames, ...outputNames, ...outputNames.map(name => 'target_' + name),
    ];
    await writeFile(join(folder, 'test-settings.json'), JSON.stringify({
      model: modelFile, vtsVersion: state.vTubeStudioVersion, plannedFramesPerSecond, count,
      mapping: mapping.map(({ Input, OutputLive2D, InputRangeLower, InputRangeUpper, OutputRangeLower, OutputRangeUpper, Smoothing }) =>
        ({ Input, OutputLive2D, InputRangeLower, InputRangeUpper, OutputRangeLower, OutputRangeUpper, Smoothing })),
    }, null, 2) + '\n');
    for (let run = 1; run <= count; run++) {
      const rows = [columns.join(',')];
      const start = performance.now();
      let frame = 0;
      console.log('Running repetition ' + run + '/' + count + '.');
      for (const { name, frames, input } of phases) {
        const target = expectedValues(input);
        for (let phaseFrame = 0; phaseFrame < frames; phaseFrame++, frame++) {
          const scheduled = frame * 1000 / plannedFramesPerSecond;
          const wait = start + scheduled - performance.now();
          if (wait > 0) await sleep(wait);
          const sent = performance.now() - start;
          const [ack, observation] = await Promise.all([inject(input), api.request('Live2DParameterListRequest')]);
          assert(observation.data.modelID === initial.modelID, 'The loaded model changed during the test.');
          const byName = new Map(observation.data.parameters.map(row => [row.name, row.value]));
          const measured = outputNames.map(key => byName.get(key));
          assert(measured.every(Number.isFinite), 'A model parameter value is missing.');
          rows.push([
            run, name, phaseFrame, scheduled.toFixed(3), sent.toFixed(3),
            (ack.time - start).toFixed(3), (observation.time - start).toFixed(3),
            ...inputNames.map(key => input[key]), ...measured, ...target,
          ].join(','));
        }
      }
      await writeFile(join(folder, 'run-' + run + '.csv'), rows.join('\n') + '\n');
    }
    await inject(neutral);
    console.log('CSV capture completed.');
  } finally {
    api.close();
  }
}
