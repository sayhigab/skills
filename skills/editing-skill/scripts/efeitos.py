"""Gera uma faixa de efeitos sincronizada em WAV mono, 48 kHz, sem dependências."""
import argparse
from array import array
from math import exp, sin, tau
from pathlib import Path
from random import Random
import sys
import wave

RATE = 48000
LENGTH = {'toque': .075, 'impacto': .36, 'passagem': .42, 'brilho': .54}


def sound(kind, n, rng):
    smooth = 0
    for i in range(n):
        t, u = i/RATE, i/n
        if kind == 'toque':
            x = sin(tau*970*t)*exp(-72*t)
        elif kind == 'impacto':
            phase = 58*t + 3*(1-exp(-48*t))
            x = (sin(tau*phase)+.18*rng.uniform(-1,1)*exp(-90*t))*exp(-13*t)
        elif kind == 'brilho':
            x = (.6*sin(tau*880*t)+.4*sin(tau*1320*t))*exp(-8*t)
        else:
            smooth += (.05+.46*u)*(rng.uniform(-1,1)-smooth)
            x = 1.6*smooth*sin(u*tau/2)**3
        yield x*min(1,i/48,(n-1-i)/240)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('saida', type=Path)
    p.add_argument('--segundos', required=True, type=float)
    p.add_argument('--evento', required=True, action='append',
                   help='segundo:efeito:ganho_dB. Efeitos disponíveis ' + ', '.join(LENGTH))
    a = p.parse_args()
    if not .01 <= a.segundos <= 600:
        p.error('Gere trechos entre 0,01 e 600 segundos.')
    mix = array('f', [0])*round(a.segundos*RATE)
    for spec in a.evento:
        try:
            when, kind, db = spec.split(':')
            t, gain = float(when), float(db)
        except ValueError:
            p.error('Use segundo:efeito:ganho_dB')
        if kind not in LENGTH or not 0 <= t < a.segundos or not -90 <= gain <= 0:
            p.error('Confira tempo, efeito e ganho de -90 a 0 dB em '+spec)
        length = round(LENGTH[kind]*RATE)
        start = round(t*RATE)
        if kind == 'passagem':
            start -= length//2
        if start < 0 or start+length > len(mix):
            p.error('Efeito ultrapassa os limites da faixa em '+spec)
        amplitude = 10**(gain/20)
        for i,x in enumerate(sound(kind,length,Random(23)),start):
            mix[i] += x*amplitude
    peak = max(map(abs,mix))
    scale = .88/max(.88,peak)
    data = array('h',(round(x*scale*32767) for x in mix))
    if sys.byteorder == 'big':
        data.byteswap()
    with a.saida.open('xb') as stream, wave.open(stream,'wb') as out:
        out.setparams((1,2,RATE,0,'NONE',''))
        out.writeframes(data.tobytes())
    print(f'{a.saida} | {len(a.evento)} eventos | ganho de proteção {scale:.3f}')


if __name__ == '__main__':
    main()
