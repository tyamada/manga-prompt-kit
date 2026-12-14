"""Apply the v9 face-key changes to the prepared v8 model source."""
import argparse
from pathlib import Path
from shutil import copyfile


HAIR_AND_NOSE = """    // Outer hair measurements in the 640 x 960 comparison camera.
    // Each row gives y, model left, left correction, model right, right correction.
    static final float[][][] HAIR_PROFILE = {
        {{80,262,-2,362,8},{115,250,-3,370,7},{150,247,2,376,6}},
        {{80,264,7,367,4},{115,253,1,378,2},{150,250,5,384,-1}},
        {{80,268,-1,371,-4},{115,257,0,382,-2},{150,253,2,386,-1}},
        {{80,268,-6,371,-6},{115,256,-4,383,-3},{150,253,-3,386,-4}},
        {{80,274,-9,375,1},{115,263,-8,389,0},{150,258,-5,393,-4}},
    };

    static float mix(float a,float b,float amount){return a+(b-a)*amount;}
    static float profile(int key,int field,float y){
        var rows=HAIR_PROFILE[key];
        int i=y<rows[1][0]?0:1;
        float amount=Math.max(0,Math.min(1,(y-rows[i][0])/(rows[i+1][0]-rows[i][0])));
        return mix(rows[i][field],rows[i+1][field],amount);
    }

    static float hairShift(int key,float x,float y){
        float left=1-fade((x-profile(key,1,y)-3)/28);
        float right=1-fade((profile(key,3,y)-x-3)/28);
        float height=fade((y-49)/29)*(1-fade((y-159)/61));
        return height*(left*profile(key,2,y)+right*profile(key,4,y));
    }

    // Inverse offsets traced at the v8 skin/ink crossings after the hair warp.
    // The supports end before the chin tip and don't overlap the eye or ear keys.
    static final float[][][] LOWER_FACE_HOLD = {
        {{276,165,0},{334,165,-2.42f},{281,175,-.14f},{324,175,-1.55f}},
        {{287,165,-.93f},{348,165,-.80f},{295,175,-.63f},{338,175,-.30f}},
        {{292,165,-.24f},{352,165,.89f},{301,175,-.25f},{343,175,.51f}},
        {{293,165,.72f},{353,165,1.77f},{302,175,.39f},{344,175,1}},
        {{307,165,.94f},{372,165,.17f},{318,175,.76f},{365,175,.32f}},
    };
    static float cheekHold(int key,float x,float y){
        float offset=0;
        for(float[] point:LOWER_FACE_HOLD[key]){
            float height=1-fade((Math.abs(y-point[1])-1)/8);
            offset+=point[2]*height*jawWindow(x,point[0],2,13);
        }
        return offset;
    }

    static void artFaceKeys(float[] xy,int i,float originalX,float originalY,float angle){
        float x=xy[i]*.9375f+20,y=xy[i+1]*.9375f;
        float slot=Math.max(0,Math.min(4,angle/8+2));
        int first=Math.min(3,(int)slot);
        float edge=mix(hairShift(first,x,y),hairShift(first+1,x,y),slot-first);

        float turn=Math.max(-1,Math.min(1,angle/16));
        float fringeX=320+(turn<0?24:25)*turn;
        float fringe=jawWindow(x,fringeX,5,27)*fade((y-86)/28)*(1-fade((y-140)/15));
        float tip=fade((y-116)/22);
        float fringeShift=turn*fringe*(2.0f+4.0f*tip);
        float noseX=originalX*.9375f+20;
        float noseY=originalY*.9375f;
        float nose=jawWindow(noseX,322,3,11)*jawWindow(noseY,151,5,10)*(1-fade((y-153)/8));
        float bridge=turn*nose*(1.15f+(noseY-152)*.38f);
        // The old cheek and chin geometry is fixed below the fringe. Widen the
        // hold across the jaw so neighboring warp vertices stay fixed as well.
        float lowerFaceCenter=322+22*turn;
        float lowerFaceExtent=44+5*Math.abs(turn);
        float inner=1-fade((Math.abs(x-lowerFaceCenter)-lowerFaceExtent)/12);
        float keep=1-inner*fade((y-142)/12);
        edge*=keep;
        fringe*=keep;

        float hold=mix(cheekHold(first,x,y),cheekHold(first+1,x,y),slot-first);
        xy[i]+=(edge+fringeShift+bridge+hold)/.9375f;
        xy[i+1]+=(-.7f*Math.abs(turn)*fringe*tip+.12f*(noseY-156)*nose*Math.abs(turn))/.9375f;
    }

"""


def replace(code, old, new):
    if code.count(old) != 1:
        raise ValueError(f"Expected one match for {old!r}")
    return code.replace(old, new, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("v8_work", type=Path, help="prepared v8 inputs, including TrackingModel.java")
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    sprites = {row.split(',')[0] for row in (args.v8_work / 'sprites.csv').read_text().splitlines()}
    for file in args.v8_work.iterdir():
        if not file.is_file():
            continue
        if (file.suffix == ".png" and not file.name.startswith("texture_")
            and (file.stem.startswith(("Body", "Fringe", "Blink", "Brow", "Ear", "Iris", "Lash", "Sclera"))
                 or file.stem in ("Lip", "Mouth") or file.stem in sprites)):
            copyfile(file, args.work / file.name)
        if file.name in {
            "placements.csv", "sprites.csv", "ear-keys.csv", "feature-turn.csv",
            "head-landmarks.csv", "head-warp.csv", "manifest.json",
            "wave.motion3.json", "explain.motion3.json", "bow.motion3.json", "shift.motion3.json",
        }:
            copyfile(file, args.work / file.name)

    code = (args.v8_work / "TrackingModel.java").read_text(encoding="utf-8")
    code = code.replace("tracking-v8", "tracking-v9").replace("表情・追従 v8", "表情・追従 v9")
    code = replace(code, "    static void headX(", HAIR_AND_NOSE + "    static void headX(")
    code = replace(code, "applyJawCorrection(xy,i,(float)weights[0]);",
                   "applyJawCorrection(xy,i,(float)weights[0]);\n        artFaceKeys(xy,i,x,y,(float)weights[0]);")

    # The aperture, lash and closed line share the same projection.
    code = code.replace("*(1-.49f*far)", "*(1-.58f*far)")
    code = replace(code, "float heightScale=openness*(1-.24f*happy+.21f*v.get(3));",
        """float astonishment=v.get(3);
                float heightScale=openness*(1-.24f*happy-.11f*far
                                  +astonishment*(y<0?.61f:.33f));""")
    code = replace(code, "-happy*.67f*curved;",
                   "-happy*.84f*curved+turn*far*x*.42f;")
    code = replace(code, "xy[i+1]-=3.8f*v.get(1)*Math.max(0,1-x*x);",
                   "xy[i+1]+=-3.8f*v.get(1)*Math.max(0,1-x*x)+v.get(2)/16f*far*x*.42f;")

    code = replace(code, "BuildNagi.Key value) throws Exception", "BuildNagi.Key value,BuildNagi.Key yaw) throws Exception")
    code = replace(code, "featureForms(brow,List.of(value)", "featureForms(brow,List.of(value,yaw)")
    code = replace(code, "xy[i+1]+=-3.9f*v.get(0)+.7f*v.get(0)*x*(side.equals(\"R\")?1:-1);",
        """float turn=v.get(1)/16f;
                float far=Math.min(1,Math.max(0,side.equals("R")?-turn:turn));
                xy[i]=CX+(xy[i]-CX)*(1-.26f*far);
                xy[i+1]+=-4.8f*v.get(0)+(1.05f*v.get(0)*x*(side.equals("R")?1:-1))
                         -1.15f*far*(1-x*x)+.85f*turn*x;""")
    code = replace(code, 'brow("R",places[2],browR);', 'brow("R",places[2],browR,affectEye);')
    code = replace(code, 'brow("L",places[3],browL);', 'brow("L",places[3],browL,affectEye);')

    code = replace(code, "BuildNagi.Key smile,BuildNagi.Key thought)",
                   "BuildNagi.Key smile,BuildNagi.Key thought,BuildNagi.Key surprise,BuildNagi.Key yaw)")
    code = replace(code, "var keys=List.of(open,width,smile,thought);",
                   "var keys=List.of(open,width,smile,thought,yaw);")
    code = replace(code, "*(1+.20f*v.get(1)+.06f*v.get(2));",
                   "*(1+.20f*v.get(1)+.06f*v.get(2))*(1-.14f*Math.abs(v.get(4))/16);")
    code = replace(code, "xy[i+1]-=v.get(2)*(1.45f*x*x-.34f);",
                   "xy[i+1]+=.65f*(v.get(4)/16)*x-v.get(2)*(2.45f*x*x-.42f);")
    code = replace(code, "featureForms(cavity,keys,", "featureForms(cavity,List.of(open,width,smile,surprise,yaw),")
    code = replace(code, "float widthScale=.82f+.18f*openness;",
        """float round=v.get(3)*(1-fade((openness-.38f)/.61f));
                float widthScale=(.82f+.18f*openness)*(1-.37f*round)*(1-.13f*Math.abs(v.get(4))/16);""")
    code = replace(code, "widthScale*(1+.22f*v.get(1)+.08f*v.get(2));",
                   "widthScale*(1+.22f*v.get(1)+.08f*v.get(2))*(1-.23f*round*Math.min(1,Math.abs(y)/5));")
    code = replace(code, "y*(y<0?.36f+.41f*openness:.11f+.94f*openness)",
                   "y*(y<0?.36f+.41f*openness+.38f*round:.11f+.94f*openness+.73f*round)")
    code = replace(code, "-v.get(2)*(1.45f*x*x-.28f)+.15f;",
                   "-v.get(2)*(1.72f*x*x-.28f)+.15f+.58f*(v.get(4)/16)*x;")
    code = replace(code, "mouth(places[4],open,width,smile,thought);",
                   "mouth(places[4],open,width,smile,thought,surprise,affectEye);")
    (args.work / "TrackingModel.java").write_text(code, encoding="utf-8")


if __name__ == "__main__":
    main()
