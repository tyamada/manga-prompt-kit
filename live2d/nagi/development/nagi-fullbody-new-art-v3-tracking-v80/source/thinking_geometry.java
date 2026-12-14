    static float[] thinkEyeShift(String side,float thinking){
        boolean screenLeft=side.equals("R");
        float[] middle=screenLeft?new float[]{-3.10f,1.13f,-.15f,-1.0f}:
                                  new float[]{-5.70f,1.15f,-.10f,-1.0f};
        float[] full=screenLeft?new float[]{-4.0f,1.15f,-.17f,-1.35f}:
                                new float[]{-6.85f,1.17f,-.16f,-1.25f};
        float[] neutral={0,1,0,0};
        if(thinking==0)return neutral;
        float[] a=thinking<=.5f?neutral:middle,b=thinking<=.5f?middle:full;
        float t=thinking<=.5f?thinking*2:(thinking-.5f)*2;
        for(int i=0;i<a.length;i++)neutral[i]=a[i]+t*(b[i]-a[i]);
        return neutral;
    }

    CDeformerGuid thinkEyeWarp(String side,CDeformerGuid parent,BuildNagi.Key open,BuildNagi.Key thinking){
        var layer=new CWarpDeformerSource(model);
        String name="ThinkEyeAperture"+side;
        layer.setId(new CDeformerId(name));layer.setLocalName(name);layer.setTargetDeformerGuid(parent);
        layer.setRow(1);layer.setCol(1);
        model.getDeformerSourceSet().add(layer,model.getDeformerSourceSet().getSources().size());
        model.getRootPart().addChild(layer,model.getRootPart().getChildren().size());
        var grid=new KeyformGridSource(layer);
        layer.setKeyformGridSource(grid);
        layer.getKeyforms().clear();
        var blinkKey=new KeyformBindingSource(grid);
        blinkKey.setParameterGuid(open.parameter().getGuid());
        blinkKey.setInterpolationType(InterpolationType.LINEAR);
        var samples=List.of(0f,.25f,.5f,1f);
        blinkKey.setKeys(new ArrayList<>(samples));
        grid.getKeyformBindings().add(blinkKey);
        var thoughtKey=new KeyformBindingSource(grid);
        thoughtKey.setParameterGuid(thinking.parameter().getGuid());
        thoughtKey.setInterpolationType(InterpolationType.LINEAR);
        thoughtKey.setKeys(new ArrayList<>(thinking.values()));
        grid.getKeyformBindings().add(thoughtKey);
        for(int t=0;t<thinking.values().size();t++)for(int o=0;o<samples.size();o++){
            float[] motion=thinkEyeShift(side,thinking.values().get(t));
            float blend=fade(samples.get(o)/.75f);
            float[] xy=BuildNagi.points(BuildNagi.X0,BuildNagi.Y0,BuildNagi.WIDTH,BuildNagi.HEIGHT,1,1);
            for(int k=0;k<xy.length;k+=2){
                float lx=xy[k]-CX, ly=xy[k+1]-CY;
                xy[k]+=blend*motion[3];
                xy[k+1]+=blend*(motion[0]+ly*(motion[1]-1)+lx*motion[2]);
            }
            var form=new CWarpDeformerForm(layer,null,BuildNagi.LOCAL);
            form.setPositions(BuildNagi.local(xy));
            form.setOpacity(1);
            layer.getKeyforms().add(form);
            var access=new KeyformGridAccessKey(List.of(new KeyOnParameter(blinkKey,o),new KeyOnParameter(thoughtKey,t)));
            grid.getKeyformsOnGrid().add(new KeyformOnGrid(access,form.getGuid()));
        }
        return layer.getGuid();
    }

    void thinkingBrow(String side,CDeformerGuid place,BuildNagi.Key yaw,BuildNagi.Key thinking) throws Exception {
        boolean screenLeft=side.equals("R");
        var brow=face("ThinkingBrow"+side,"ThinkBrow",26,10,3,7,place);
        featureForms(brow,List.of(yaw,thinking),156,26,10,3,7,(xy,v)->{
            float thought=v.get(1);
            int col=screenLeft?15:16;
            float width=(float)artKeys.get(v.get(0))[col];
            float halfToFull=Math.max(0,2*thought-1);
            float height=screenLeft?-6.9f+1.60f*halfToFull:-14.8f-1.25f*halfToFull;
            float slope=screenLeft?-.014f-.004f*halfToFull:-.195f-.111f*halfToFull;
            for(int i=0;i<xy.length;i+=2){
                float x=xy[i]-CX;
                float arch=Math.max(0,1-(x/13)*(x/13));
                xy[i]=CX+x*width*(screenLeft?.99f:1.035f)+(screenLeft?2.2f:.70f);
                xy[i+1]+=height+slope*x+(screenLeft?2.45f:0)*arch;
            }
            return fade(thought/.45f);
        });
    }

    void thinkSkin(String sample,BuildNagi.Key yaw,TreeMap<Float,Boolean> gate,
                   BuildNagi.Key frames,CDeformerGuid parent,BuildNagi.Key thinking) throws Exception {
        float x=(276-20)/.9375f,y=112/.9375f,w=97/.9375f,h=17/.9375f;
        var art=mesh("ThinkSkin"+sample,"ThinkSkin"+sample,x,y,w,h,1,1,parent);
        var points=BuildNagi.local(BuildNagi.points(x,y,w,h,1,1));
        var forms=new ArrayList<BuildNagi.Form>();
        int angle=0;
        for(boolean visible:gate.values()){
            for(int frame=0;frame<frames.values().size();frame++){
                for(int s=0;s<thinking.values().size();s++){
                    float opacity=visible&&frame<2?fade(thinking.values().get(s)/.45f):0;
                    forms.add(new BuildNagi.Form(points.clone(),198,opacity,BuildNagi.LOCAL,List.of(angle,frame,s)));
                }
            }
            angle++;
        }
        BuildNagi.setKeys(art,List.of(yaw,frames,thinking),forms);
    }


    void thinkBrowExtension(String sample,BuildNagi.Key yaw,TreeMap<Float,Boolean> gate,
                            BuildNagi.Key frames,CDeformerGuid parent,BuildNagi.Key thinking) throws Exception {
        float x=(272-20)/.9375f,y=115/.9375f,w=54/.9375f,h=13/.9375f;
        String id="ThinkBrowExtension"+sample;
        var art=mesh(id,id,x,y,w,h,1,1,parent);
        var points=BuildNagi.local(BuildNagi.points(x,y,w,h,1,1));
        var forms=new ArrayList<BuildNagi.Form>();
        var strength=withValues(thinking,.5f,1f);
        int angle=0;
        for(boolean visible:gate.values()){
            for(int frame=0;frame<frames.values().size();frame++){
                forms.add(new BuildNagi.Form(points.clone(),199,0,BuildNagi.LOCAL,List.of(angle,frame,0)));
                forms.add(new BuildNagi.Form(points.clone(),199,visible&&frame<2?1:0,
                                              BuildNagi.LOCAL,List.of(angle,frame,1)));
            }
            angle++;
        }
        BuildNagi.setKeys(art,List.of(yaw,frames,strength),forms);
    }
