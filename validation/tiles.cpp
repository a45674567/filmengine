// g++ -O3 -std=c++17 -fopenmp tiles.cpp -o tiles && OMP_NUM_THREADS=4 ./tiles > tiles.csv
// Independent toroidal point samples. Coordinates are in units of grain radius.
#include <cmath>
#include <random>
#include <cstdio>
#include <vector>
#include <algorithm>
struct Result {double mean, second, shifted;};
int main(){
  auto binary=std::fopen("maps.bin","wb");
  if(!binary) return 1;
  constexpr int N=128;
  double ds[]={.2,1.,2.,3.};
  int trials[]={2000,6500,32000,225000};
  puts("D,seed,mean_T,second_T,half_shift_mean_T");
  for(int i=0;i<4;i++){
    double d=ds[i]; int n=trials[i];
    std::vector<Result> out(n);
    #pragma omp parallel for
    for(int k=0;k<n;k++){
      std::mt19937_64 rng(78100000+300000*i+k);
      std::poisson_distribution<int> counts(256*std::log(10.)*d/1.7418201);
      std::uniform_real_distribution<double> u(0,N);
      int count=counts(rng);
      double field[2][N*N]={};
      for(int g=0;g<count;g++){
        double x=u(rng),y=u(rng);
        for(int s=0;s<2;s++){
          double a=x-.5*s,b=y-.5*s;
          double xs[16],xe[16];
          int left=(int)std::floor(a)-7;
          for(int l=0;l<16;l++){
            xs[l]=(a-(left+l))*(a-(left+l));
            xe[l]=std::exp(-2.5*xs[l]/64);
          }
          for(int j=(int)std::floor(b)-7;j<=(int)std::floor(b)+8;j++){
            double h=(b-j)*(b-j);
            double ye=2.72356*std::exp(-2.5*h/64);
            for(int l=left;l<left+16;l++){
              double r2=(h+xs[l-left])/64;
              if(r2<1)field[s][(j&127)*N+(l&127)]+=ye*xe[l-left];
            }
          }
        }
      }
      double m=0,v=0,z=0;
      for(int j=0;j<N*N;j++){
        double t=std::exp(-field[0][j]); m+=t; v+=t*t; z+=std::exp(-field[1][j]);
      }
      if(i==1 && k<4096){
        // Store independent D=1 fields in stable seed order for a spectrum check.
        std::vector<double> mapt(N*N);
        for(int j=0;j<N*N;j++) mapt[j]=std::exp(-field[0][j]);
        #pragma omp critical
        {
          std::fseek(binary,long(k)*N*N*sizeof(double),SEEK_SET);
          std::fwrite(mapt.data(),sizeof(double),N*N,binary);
        }
      }
      out[k]={m/(N*N),v/(N*N),z/(N*N)};
    }
    for(int k=0;k<n;k++) printf("%.1f,%d,%.15g,%.15g,%.15g\n",d,78100000+300000*i+k,out[k].mean,out[k].second,out[k].shifted);
    fflush(stdout);
  }
  std::fclose(binary);
}
