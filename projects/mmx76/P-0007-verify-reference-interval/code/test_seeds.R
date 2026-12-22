# Average rate at held-out sites over 16 made-up collections (about 90 seconds). Usage: Rscript test_seeds.R
suppressMessages({library(gamlss2); library(gamlss.dist)}); source("charts.R"); MEASURES <- "y1"
one <- function(seed) { set.seed(seed); K<-32; study<-rep(1:10,c(8,6,6,5,2,1,1,1,1,1)); N<-c(rep(c(110,40,30,60),length.out=25),300,280,400,260,240,150,60)
 b<-rnorm(K,0,.03); g<-rnorm(K,0,.08); s<-rep(1:K,N); n<-length(s); age<-runif(n,8,80); sex<-sample(c("female","male"),n,TRUE)
 mu<-exp(1-.002*(age-20)); sg<-.07*exp(.004*(age-20)); y1<-rBCTo(n,mu*exp(b[s]),sg*exp(g[s]),.8,12)
 d<-data.frame(id=1:n,site=sprintf("s%02d",s),study=study[s],age,sex,y1)
 F <- chart_families()["BCT"]; d$sex<-factor(d$sex); si<-names(which(table(d$site)>=100))
 r<-do.call(rbind,lapply(si,function(z) score_site(d,z,"y1","BCT",F$BCT)))
 tr<-sapply(si,function(z){i<-as.integer(substr(z,2,3));k<-study!=study[i];q<-s==i;B<-b[i]-mean(b[k]);G<-g[i]-mean(g[k])
  mean(pBCTo(qBCTo(.025,mu[q],sg[q],.8,12),mu[q]*exp(B),sg[q]*exp(G),.8,12)+1-pBCTo(qBCTo(.975,mu[q],sg[q],.8,12),mu[q]*exp(B),sg[q]*exp(G),.8,12))})
 c(total=mean((r$below+r$above)/r$n),true=mean(tr)) }
r<-do.call(rbind,parallel::mclapply(1:16,one,mc.cores=4)); d<-r[,1]-r[,2]; print(round(r,3)); cat("mean total",round(mean(r[,1]),4),"true",round(mean(r[,2]),4),"difference",round(mean(d),4),"se",round(sd(d)/4,4),"\n")
