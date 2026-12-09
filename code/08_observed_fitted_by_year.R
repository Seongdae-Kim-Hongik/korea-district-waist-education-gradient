R<-Sys.getenv("FIT_DIR");stopifnot(nzchar(R));m<-readRDS(file.path(R,"results/M01_main/model.rds"));P<-read.csv(file.path(R,"panel.csv"),colClasses=c(sigungu_cd="character"))
P<-P[order(P$year,P$area),];f<-m$summary.fitted.values;stopifnot(nrow(f)==1374,nrow(P)==1374,all(P$r_all==1))
cp<-read.csv(file.path(R,"results/M01_main/cpo.csv"));stopifnot(all(cp$year==P$year),all(cp$area==P$area))
P$pred<-P$E_std*f$mean;o<-aggregate(cbind(cases,pred)~year,P,sum);o$ratio<-o$pred/o$cases
a<-tapply(abs(P$pred/P$cases-1),P$year,median);o$median_abs_rel_error<-as.numeric(a[as.character(o$year)])
write.csv(o,file.path(R,"observed_fitted_by_year.csv"),row.names=FALSE);print(o,digits=8);cat("correlation",cor(P$pred/P$E_std,P$cases/P$E_std),"\n")
