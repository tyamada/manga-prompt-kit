    static float jawWindow(float value,float center,float full,float edge){
        return 1-fade((Math.abs(value-center)-full)/(edge-full));
    }
    // Apply on the lower-face mesh in its neutral canvas coordinates,
    // then carry it through the original v4 head turn.
    static void jawSides(float[] xy,int index,float angle){
        float weight=fade((angle-8)/8);
        if(weight==0)return;
        float x=xy[index]*.9375f+20;
        float y=xy[index+1]*.9375f;
        float height=fade((y-168)/5)*(1-fade((y-178)/8));
        if(height==0)return;
        float left=jawWindow(x,301,7,18);
        float right=jawWindow(x,343,6,17);
        xy[index]-=height*weight*(5.35f*left+5.10f*right)/.9375f;
    }

    void setLocalJawKeys(CArtMeshSource mesh,BuildNagi.Key selector,BuildNagi.Key jaw,
                         TreeMap<Float,Float> values,float[] base,int drawOrder){
        var pose=new BuildNagi.Key(selector.parameter(),List.copyOf(values.keySet()),null);
        var yawVertices=new ArrayList<float[]>();
        for(float angle:jaw.values()){
            float[] points=base.clone();
            for(int i=0;i<points.length;i+=2)jawSides(points,i,angle);
            yawVertices.add(BuildNagi.local(points));
        }
        var forms=new ArrayList<BuildNagi.Form>();
        int poseIndex=0;
        for(float opacity:values.values()){
            for(int angleIndex=0;angleIndex<yawVertices.size();angleIndex++){
                forms.add(new BuildNagi.Form(yawVertices.get(angleIndex).clone(),drawOrder,opacity,
                                           BuildNagi.LOCAL,List.of(poseIndex,angleIndex)));
            }
            poseIndex++;
        }
        BuildNagi.setKeys(mesh,List.of(pose,jaw),forms);
    }
