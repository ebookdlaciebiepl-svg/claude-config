#!/bin/bash
# Syntetyczne, czysto tonalne efekty (ffmpeg aevalsrc) – BEZ szumu (żadnego whoosh/szurania).
# Paleta akcentów przejść PRZED->PO; każda rolka wybiera w JSON własny zestaw (rooms[].accent + rooms[].pitch).
mkdir -p "$(dirname "$0")/sfx" && cd "$(dirname "$0")/sfx" || exit 1; rm -f whoosh.wav
F="ffmpeg -v error -y"; R=48000
g() { $F -f lavfi -i "aevalsrc='$2':s=$R:d=$3" -ac 2 "$1.wav"; }
g click  "0.8*sin(2*PI*2400*t)*exp(-t*300)+0.5*sin(2*PI*700*(t-0.03))*exp(-(t-0.03)*180)*gte(t,0.03)" 0.12
g pop    "0.9*sin(2*PI*(260+900*exp(-t*40))*t)*exp(-t*28)" 0.16
g chime  "(0.5*sin(2*PI*1318*t)+0.35*sin(2*PI*1976*t)+0.25*sin(2*PI*2637*t))*exp(-t*4.5)*min(1,t*200)" 0.9
g chime2  "(0.6*sin(2*PI*1568*t)*exp(-t*5)+0.6*sin(2*PI*2093*(t-0.13))*exp(-(t-0.13)*5)*gte(t,0.13))*min(1,t*300)" 1.0
g drop    "0.8*sin(2*PI*(700*t+9000*t*t))*exp(-t*30)*lt(t,0.12)+0.6*sin(2*PI*(950*(t-0.2)+11000*(t-0.2)*(t-0.2)))*exp(-(t-0.2)*32)*gte(t,0.2)*lt(t,0.32)" 0.4
g glass   "(0.5*sin(2*PI*1244*t)*exp(-t*3)+0.3*sin(2*PI*2861*t)*exp(-t*5)+0.2*sin(2*PI*4478*t)*exp(-t*8))*min(1,t*150)" 1.1
g ding    "(0.7*sin(2*PI*2637*t)+0.15*sin(2*PI*5274*t))*exp(-t*6)*min(1,t*400)" 0.7
g pluck   "(sin(2*PI*392*t)*exp(-t*7)+0.5*sin(2*PI*784*t)*exp(-t*10)+0.33*sin(2*PI*1176*t)*exp(-t*13)+0.25*sin(2*PI*1568*t)*exp(-t*16)+0.2*sin(2*PI*1960*t)*exp(-t*19))*0.55*min(1,t*800)" 0.8
g marimba "(sin(2*PI*523*t)+sin(2*PI*659*t)+sin(2*PI*784*t)+0.3*sin(2*PI*2040*t)*exp(-t*20))*0.28*exp(-t*7)*min(1,t*600)" 0.7
g kalimba "(0.7*sin(2*PI*880*t)+0.2*sin(2*PI*5460*t)*exp(-t*25))*exp(-t*6)*min(1,t*500)" 0.7
g vibes   "(0.5*sin(2*PI*698*t)+0.4*sin(2*PI*880*t))*(1+0.3*sin(2*PI*6*t))*exp(-t*3.5)*min(1,t*200)" 1.1
