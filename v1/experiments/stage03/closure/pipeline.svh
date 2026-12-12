    bigv<=flip?aligned:{1'b0,swap?term:product,27'b0};
    smallv<=flip?{1'b0,product,27'b0}:aligned;frac<=|(smaller&discard_mask);
    sub<=hb.s!=bc;hc<=hb;hc.s<=(swap||flip)?bc:hb.s;hc.e<=swap?we:pe;
    plus<=addition;minus<=subtract;sub0<=sub;hc_pipe<=hc;sticky0<=frac;
    cap0<=cap_bit(hc.e);amt0<=right_amt(hc.e);
    // Register the whole transaction together; keep the shifted data at bit zero.
    if(DEEP)u<={hc_pipe,sticky0,amt0,cap0,sub0?minus:plus};
    else u<={hc,frac,right_amt(hc.e),cap_bit(hc.e),sub?subtract:addition};
    stage_q<=u;count_q<=count_comb;
    fin<=DEEP?align_result(stage_q,count_q):align_result(u,count_comb);
    finish_q<=fin;
    fused<=rounded(DEEP?finish_q:fin);
