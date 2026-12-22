// FP64 reference. Grain positions in pixels on a periodic 16 x 16 domain.
// Each realization has a separate seed. No shared draws or parallel reductions.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <random>
#include <vector>

constexpr int N=128, P=N*N, S=8;
struct Grain {double x,y,r;};

static void splat(double *field, Grain g, double tau) {
    int x0=std::ceil(g.x-g.r), x1=std::floor(g.x+g.r);
    double a[33], b[33], scale=2.5/(g.r*g.r);
    for(int x=x0;x<=x1;x++){
        a[x-x0]=(x-g.x)*(x-g.x);
        if(tau>0) b[x-x0]=std::exp(-scale*a[x-x0]);
    }
    for(int y=std::ceil(g.y-g.r);y<=g.y+g.r;y++){
        double dy2=(y-g.y)*(y-g.y), limit=g.r*g.r-dy2;
        double *line=field+(y&(N-1))*N;
        if(tau==0){
            double span=std::sqrt(std::max(0.,limit));
            int lo=std::floor(g.x-span)+1,hi=std::ceil(g.x+span);
            for(int x=lo;x<hi;x++) line[x&(N-1)]=1;
        }else{
            double amp=tau*std::exp(-scale*dy2);
            for(int x=x0;x<=x1;x++)
                if(a[x-x0]<limit) line[x&(N-1)]+=amp*b[x-x0];
        }
    }
}

static std::vector<Grain> generate(uint64_t seed, double count, bool variable){
    std::mt19937_64 rng(seed);
    int n=std::poisson_distribution<int>(count)(rng);
    std::uniform_real_distribution<double> pos(0,N);
    std::normal_distribution<double> z;
    std::vector<Grain> grains(n);
    for(auto &g:grains){
        double r=variable ? std::clamp(std::exp(.35*z(rng)),.4,2.) : 1.;
        g={pos(rng),pos(rng),S*r};
    }
    return grains;
}

extern "C" int events(uint64_t seed, double count, int variable, double *out, int cap){
    auto grains=generate(seed,count,variable);
    if((int)grains.size()>cap) return -1;
    for(auto g:grains){ *out++=g.x; *out++=g.y; *out++=g.r; }
    return grains.size();
}

extern "C" void fields(uint64_t seed,int trials,double count,int variable,double tau,
                       double *stats,double *maps,int keep){
    #pragma omp parallel for schedule(static)
    for(int k=0;k<trials;k++){
        auto grains=generate(seed+k,count,variable);
        std::array<double,P> a{},b{};
        for(auto g:grains){
            splat(a.data(),g,tau);
            splat(b.data(),{g.x-.5,g.y-.5,g.r},tau);
        }
        double x=0,y=0,z=0;
        for(int i=0;i<P;i++){
            double v=tau==0 ? 1-a[i] : std::exp(-a[i]);
            x+=v; y+=v*v; z+=tau==0 ? 1-b[i] : std::exp(-b[i]);
            if(k<keep) maps[size_t(k)*P+i]=v;
        }
        stats[3*k]=x/P; stats[3*k+1]=y/P; stats[3*k+2]=z/P;
    }
}
