// SPDX-License-Identifier: MIT
#include "xr.hpp"
#include <cassert>
#include <cstdio>
int main(){
  unsigned n=0;
  for(unsigned f=552;f<=555;++f){
    const unsigned b=x1exr::step(f);
    for(uint64_t i=0;i<1024u;i++){
      uint64_t r=(i+214)&1023,g=1023-i, a=i<384?384:i>894?894:i;
      uint64_t packed=b==8?(i<<6)|(g<<22)|(r<<38)|(i<<54):i|(g<<10)|(r<<20);
      uint64_t want=b==8?(i<<6)|(g<<22)|(r<<38)|(a<<54):packed;
      uint8_t in[12]={},half[12]={},out[12]={};
      memcpy(in+1,&packed,b);out[b+1]=99;half[9]=88;
      x1exr::importRow(f,1,in+1,half+1);x1exr::exportRow(f,1,half+1,out+1);
      assert(!memcmp(out+1,&want,b)&&out[b+1]==99&&half[9]==88);
      _Float16 h[4];memcpy(h,half+1,8);
      assert(float(h[3])>=0&&float(h[3])<=1);
      if(i==384)assert(float(h[2])==0.f);
      if(i==894)assert(float(h[2])==1.f);
      if(i==0)assert(float(h[2])<0.f);
      ++n;
    }
    size_t p=0;assert(x1exr::region(f,64,2,0,0,64,2,p,128*b)&&p==64*b);
    assert(!x1exr::region(f,64,2,0,0,64,2,p,128*b-1));
    assert(!x1exr::region(f,64,2,1,0,64,2,p,128*b));
    p=SIZE_MAX;assert(!x1exr::region(f,64,2,0,0,64,2,p,0));
  }
  std::printf("PASS %u XR10 CPU row cases and bounds\n",n);
}