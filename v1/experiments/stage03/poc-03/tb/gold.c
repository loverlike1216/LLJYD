#include <stdint.h>
#include "softfloat.h"
__declspec(dllexport) uint64_t calc(uint32_t op, uint32_t rm, uint32_t a,uint32_t b,uint32_t c){
    float32_t x={a},y={b},z={c};
    uint32_t v=0;
    softfloat_detectTininess=softfloat_tininess_afterRounding;
    softfloat_exceptionFlags=0;softfloat_roundingMode=rm;
    switch(op){
      case 0:v=f32_add(x,y).v;break;
      case 1:v=f32_sub(x,y).v;break;
      case 2:v=f32_mul(x,y).v;break;
      case 3:case 4:case 5:case 6:
        if(op>4)x.v^=0x80000000;
        if(op==4||op==6)z.v^=0x80000000;
        v=f32_mulAdd(x,y,z).v; break;
      case 7:v=f32_div(x,y).v;break;
      case 8:v=f32_sqrt(x).v;break;
      case 9:v=i32_to_f32((int32_t)a).v;break;
      case 10:v=ui32_to_f32(a).v;break;
      case 11:v=f32_to_i32(x,rm,1);break;
      case 12:v=f32_to_ui32(x,rm,1);break;
      case 13:v=f32_eq(x,y);break;
      case 14:v=f32_lt(x,y);break;
      case 15:v=f32_le(x,y);break;
      default:v=a+b;
    }
    return ((uint64_t)softfloat_exceptionFlags<<32)|v;
}
