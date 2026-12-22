// Render any ascending list of x samples, with y spaced at 1/8.
// Events are world coordinates. Discard contributors outside the support.
// A tile sees the full two-unit halo, even across the density discontinuity.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>

extern "C" void raster(const double *grains,const int64_t *offsets,int count,
                       double peak,const double *x,int nx,double y0,int ny,double *output){
    #pragma omp parallel for schedule(static)
    for(int k=0;k<count;k++){
        double *out=output+size_t(k)*nx*ny;
        std::fill(out,out+nx*ny,0.);
        for(int64_t i=offsets[k];i<offsets[k+1];i++){
            double a=grains[3*i], b=grains[3*i+1], r=grains[3*i+2];
            int start=std::lower_bound(x,x+nx,a-r)-x;
            int end=std::upper_bound(x,x+nx,a+r)-x;
            if(start==end) continue;
            double scale=2.5/(r*r), ys[33];
            int ymin=std::max(0,int(std::ceil((b-y0-r)*8)));
            int ymax=std::min(ny-1,int(std::floor((b-y0+r)*8)));
            if(peak>0) for(int j=ymin;j<=ymax;j++){
                double v=y0+j*.125-b;
                ys[j-ymin]=std::exp(-scale*v*v);
            }
            for(int col=start;col<end;col++){
                double dx=x[col]-a, half=std::sqrt(std::max(0.,r*r-dx*dx));
                int lo=std::max(ymin,int(std::floor((b-y0-half)*8))+1);
                int hi=std::min(ymax,int(std::ceil((b-y0+half)*8))-1);
                double *line=out+col*ny;
                if(peak==0){
                    for(int j=lo;j<=hi;j++) line[j]=1.;
                }else{
                    double w=peak*std::exp(-scale*dx*dx);
                    for(int j=lo;j<=hi;j++) line[j]+=w*ys[j-ymin];
                }
            }
        }
        for(int j=0;j<nx*ny;j++)
            out[j]=peak==0 ? 1.-out[j] : std::exp(-out[j]);
    }
}
