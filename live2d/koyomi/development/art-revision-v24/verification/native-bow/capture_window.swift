import AppKit
import Foundation
import ScreenCaptureKit
import AVFoundation

final class RecordingDelegate: NSObject, SCRecordingOutputDelegate {
    var failure: Error?
    var finished = false

    func recordingOutputDidStartRecording(_ recordingOutput: SCRecordingOutput) {
        print("recording")
        fflush(stdout)
    }

    func recordingOutputDidFinishRecording(_ recordingOutput: SCRecordingOutput) {
        finished = true
    }

    func recordingOutput(_ recordingOutput: SCRecordingOutput, didFailWithError error: Error) {
        failure = error
        finished = true
    }
}

@main
struct Capture {
    @MainActor

    static func main() async throws {
        guard CommandLine.arguments.count == 3, let duration = Double(CommandLine.arguments[2]) else {
            throw NSError(domain: "Usage: capture-window output.mp4 seconds", code: 1)
        }
        _ = NSApplication.shared

        let content = try await SCShareableContent.excludingDesktopWindows(true, onScreenWindowsOnly: true)
        let candidates = content.windows.filter {
            $0.owningApplication?.bundleIdentifier == "com.Denchi.VTubeStudio" && $0.windowLayer == 0
        }
        guard let window = candidates.max(by: { $0.frame.width * $0.frame.height < $1.frame.width * $1.frame.height }) else {
            throw NSError(domain: "No visible VTube Studio window", code: 2)
        }
        let config = SCStreamConfiguration()
        let width = window.frame.width
        let height = window.frame.height
        config.sourceRect = CGRect(x: width / 6, y: height * 0.0701,
                                   width: width * 2 / 3, height: height * 0.625)
        config.width = Int(config.sourceRect.width.rounded()) * 2
        config.height = Int(config.sourceRect.height.rounded()) * 2
        config.scalesToFit = true
        config.minimumFrameInterval = CMTime(value: 1, timescale: 60)
        config.queueDepth = 5
        config.capturesAudio = false
        config.excludesCurrentProcessAudio = true
        config.captureMicrophone = false
        config.showsCursor = false
        config.ignoreShadowsSingleWindow = true
        let filter = SCContentFilter(desktopIndependentWindow: window)
        let stream = SCStream(filter: filter, configuration: config, delegate: nil)
        let settings = SCRecordingOutputConfiguration()
        settings.outputURL = URL(fileURLWithPath: CommandLine.arguments[1])
        settings.outputFileType = .mp4
        settings.videoCodecType = .h264
        let delegate = RecordingDelegate()
        let recorder = SCRecordingOutput(configuration: settings, delegate: delegate)
        try stream.addRecordingOutput(recorder)
        try await stream.startCapture()
        try await Task.sleep(for: .seconds(duration))
        try await stream.stopCapture()
        for _ in 0..<80 where !delegate.finished {
            try await Task.sleep(for: .milliseconds(100))
        }
        if let error = delegate.failure { throw error }
        guard delegate.finished else {
            throw NSError(domain: "Recording did not finish writing", code: 3)
        }
    }
}
