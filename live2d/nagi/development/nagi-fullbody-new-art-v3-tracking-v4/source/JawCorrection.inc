    // Coordinates are from the neutral-aligned 640x960 Core comparison.
    // Only the lower face turns farther; the two ear parts and eye/mouth
    // placements are on their existing independent deformer branches.
    static final float[][] RIGHT_JAW_CORRECTION = {
        {307,165, 7.40f, 8.0f, 5.5f},
        {320,175,-7.10f, 8.5f, 5.4f},
        {369,165,-1.20f, 6.3f, 7.5f},
        {363,175,-1.10f, 7.5f, 6.5f},
        {348,190, 6.55f, 13.0f, 8.0f},
    };
    static final float[][] LEFT_JAW_CORRECTION = {
        {276,165,-1.35f, 8.5f, 7.0f},
        {334,165,-4.15f, 7.5f, 6.8f},
        {281,175,-.7f,   8.0f, 6.0f},
        {324,175, 2.2f,  8.0f, 7.0f},
        {299,190,-2.55f, 13.0f, 7.5f},
    };
    static void applyJawCorrection(float[] xy,int index,float angle){
        float strength=fade((Math.abs(angle)-8)/8);
        if(strength==0)return;
        float sx=xy[index]*.9375f+20;
        float sy=xy[index+1]*.9375f;
        float vertical=fade((sy-151)/10)*(1-fade((sy-199)/18));
        if(vertical==0)return;
        double shift=0;
        for(float[] point:angle>0?RIGHT_JAW_CORRECTION:LEFT_JAW_CORRECTION){
            float x=(sx-point[0])/point[3],y=(sy-point[1])/point[4];
            shift+=point[2]*Math.exp(-.5*(x*x+y*y));
        }
        xy[index]+=(float)(shift*strength*vertical/.9375);
    }
