# Раскадровка. Время только от реплик: T(имя), E(имя), W(имя, слово)
HIT = E('n4')-.12
C1 = clk(.72); C2 = clk(W('n2', 'погасла')+.10)
# 1. двор: у каждого лампочка, у бабушки гаснет сразу
crowd = lambda g, b: [dim(base=.10), pool(.5,.80,.75,.16,a=.22),
  P('extras_3', .37, .705, .15, r=18, seed=6),
  P('m_bags', .555, .755, .31, r=30, seed=3), P(g, .185, .80, .30, ev=[C1], r=29, seed=1, bx=.0), P(b, .815, .81, .335, ev=[C2], r=30, seed=5, bx=.0)]
ad(0, 'yard', ((.5,.60,1.10),(.5,.60,1.18)), sp=crowd([(0,'granny_4'),(.85,'granny_2')], 'hero_full2_4'), fx=[SN], vig=.4, sfx=[(.72,'click',1.)])
ad(T('n2')-.05, 'yard', ((.80,.585,2.2),(.80,.595,2.35)), sp=crowd('granny_2', 'hero_full2_4'), fx=[SN], trans='punch', vig=.45, sfx=[(C2[0]-T('n2')+.05,'click',1.15)])
# 2. рыба
c = clk(E('s1')+.12)
ad(T('s1')-.22, 'yard', ((.5,.56,1.1),(.5,.55,1.2)), sp=[dim([c],.34), pool(.5,.8,.7,.12,[c]), P('seller', .5, .775, .395, ev=[c], r=46, bx=-.10, by=.045, seed=2, shadow=False, talk=[(T('s1'),E('s1'))], enter='up'), drift(.765)], fx=[SN], vig=.45, sfx=[(0,'swish',.35),(c[0]-T('s1')+.22,'click',1.15)])
# 3. папа на диване
c = clk(E('d1')+.14)
ad(T('d1')-.28, 'room', ((.5,.57,1.12),(.5,.58,1.24)), sp=[dim([c],.52,base=.12), pool(.5,.74,.8,.14,[c]), P('sofa', .5, .745, .30, ev=[c], r=44, bx=-.12, by=.085, seed=3, talk=[(T('d1'),E('d1'))], shadow=True)], vig=.45, sfx=[(0,'swish',.35),(c[0]-T('d1')+.28,'click',1.15)])
# 4. дядя Витя
off = [(-9,0)]; Z = ((.5,.5,1.),(.5,.49,1.09)); BIG = dict(shadow=False)
ad(T('n3')-.18, 'yard', ((.5,.52,1.15),(.5,.52,1.25)), sp=[dim(base=.30), P('fish_wide', .5, .72, .40, ev=off, r=44, seed=7, dark='#6d78a8', enter='pop')], fx=[SN], vig=.55, sfx=[(0,'boing',.35)])
ad(T('n4')-.05, 'yard', ((.5,.54,1.1),(.52,.54,1.2)), sp=[dim(base=.42), post(.86,-.1,.725), P('fish_blind', .3, .72, .36, ev=off, r=40, bx=.04, seed=7, dark='#5a6494', walk=True, move=[(0,.16,.72),(HIT-T('n4')+.05,.50,.72)])], fx=[SN], vig=.55, shake=lambda lt: 5*math.exp(-(lt-(HIT-T('n4')+.05))*7) if lt > HIT-T('n4')+.05 else 0, sfx=[(.15,'snowsteps',.5),(HIT-T('n4')+.05,'thud',1.),(HIT-T('n4')+.1,'creak',.25)])
# 5. мама идёт домой, лампа горит ярче всех
ad(T('n5')-.22, 'yard', ((.5,.56,1.1),(.5,.52,1.3)), sp=[dim(base=.16), pool(.5,.72,.85,.16,a=.5), P('m_bags', .5, .725, .43, r=46, seed=3, bx=.0, enter='fade')], fx=[SN], vig=.45, sfx=[(.1,'snowsteps',.4)])
# 6. вечер первый: щёлк
c = clk(W('n6','Один')-.12)
ad(T('n6')-.25, 'hall', ((.5,.52,1.1),(.47,.5,1.22)), sp=[dim([c],.52,base=.05), pool(.45,.75,.8,.14,[c]), P([(0,'m_boot'),(E('n6')-.35-T('n6')+.25,'m_back')], .42, .745, .42, ev=[c], r=46, bx=.03, seed=3), P('b_stand', .80, .72, .27, lamp_=False, ev=[c], seed=2)], vig=.45, sfx=[(c[0]-T('n6')+.25,'click',1.2)])
# 7. чинит: табуретка, скрип, загорелась
on = (W('n7','Подкрутил')+.42, 1)
ad(T('n7')-.15, 'hall', Z, sp=[dim([on],.5,base=.05), P('B_up', .44, 1.03, .62, ev=[on], r=84, bx=.29, by=.045, seed=4, shadow=False)], cy=.815, vig=.5)
ad(W('n7','Подкрутил')-.22, 'hall', ((.5,.44,1.3),(.5,.42,1.42)), sp=[dim([on],.5,base=.05), pool(.6,.75,.8,.14,[on]), P('m_back', .74, .745, .40, ev=[on], r=46, bx=-.03, by=.075, seed=3, sway=.3), P('b_stool', .50, .745, .47, ev=[on], lamp_=False, seed=2, shake=.002)], trans='punch', vig=.45, sfx=[(.12,'squeak',.45),(.42,'squeak',.5),(on[0]-W('n7','Подкрутил')+.22,'ding',.4)])
# 8. назавтра опять
c = clk(W('n8','опять')+.18)
ad(T('n8')-.1, 'hall', Z, sp=[dim([c],.52,base=.05), P('M_say', .52, 1.03, .66, ev=[c], r=82, by=.085, bx=-.03, seed=3, shadow=False, talk=[(T('n8')-.1,E('n8')+.1)])], trans='punch', cy=.815, vig=.5, sfx=[(0,'swish',.4),(c[0]-T('n8')+.1,'click',1.2)])
# 9. не стал чинить, стал слушать
ad(T('n9')-.12, 'hall', ((.5,.55,1.12),(.5,.53,1.22)), sp=[dim(base=.10), pool(.5,.75,.8,.14,a=.25), P('b_stand', .5, .745, .40, r=46, seed=2)], vig=.45, sfx=[(0,'tick',.4),(.6,'tick',.4),(1.2,'tick',.4)])
ad(T('n10')-.08, 'hall', ((.5,.5,1.),(.52,.52,1.18)), sp=[dim(base=.14), P('B_up', .44, 1.03, .62, r=84, bx=.29, by=.045, seed=2, shadow=False)], cy=.815, vig=.55, sfx=[(.3,'tick',.45),(.9,'tick',.45),(1.5,'tick',.45)])
# 10. «Да не устала я»
c = clk(E('m1')+.22); m_ = T('m1')-.45
ad(m_, 'hall', ((.5,.5,1.),(.5,.53,1.16)), sp=[dim([c],.52,base=.05), P([(0,'M_tired'),(.42,'M_say'),(E('m1')+.12-m_,'M_tired'),(c[0]+.55-m_,'M_eyes')], .5, 1.03, .66, ev=[c], r=82, by=.085, bx=-.04, seed=3, shadow=False, talk=[(T('m1'),E('m1'))])], cy=.815, vig=.5, sfx=[(.05,'tick',.4),(c[0]-m_,'click',1.35)])
# 11. понял
ad(T('n11')-.42, 'hall', ((.5,.5,1.),(.5,.55,1.2)), sp=[dim(base=.30), P('B_sad', .5, 1.03, .62, r=78, by=.085, bx=.0, seed=2, shadow=False, dark='#8088b0')], cy=.815, vig=.6)
# 12. посуда
a_ = T('n13')-.62
ad(T('n12')-.25, 'kitchen', ((.44,.50,1.12),(.46,.49,1.25)), sp=[dim(base=.16), pool(.45,.68,.8,.13,a=.25), P('b_wash', .455, .725, .43, r=44, seed=2)], fx=[foam(.47,.46)], vig=.42, sfx=[(0,'water',.35),(a_-T('n12')+.25,'plate',.95)])
ad(T('n13')-.34, 'kitchen', ((.5,.55,1.25),(.5,.54,1.35)), sp=[dim(base=.10), pool(.5,.75,.8,.13,a=.25), P('b_plate', .5, .735, .44, r=48, seed=2)], fx=[shards(.62,.73,-.22), foam(.42,.42,6)], trans='punch', vig=.42, sfx=[(E('n13')-T('n13')+.34,'boing',.3)])
# 13. брат
ad(T('n14')-.28, 'room', ((.5,.57,1.12),(.5,.58,1.22)), sp=[dim(base=.42), pool(.5,.66,.9,.2,a=.30), P('bed_read', .5, .74, .37, r=40, bx=.13, by=.05, seed=2)], vig=.5, sfx=[(0,'swish',.3)])
c = clk(T('n15')-.55)
ad(T('n15')-.62, 'room', ((.5,.58,1.22),(.48,.59,1.38)), sp=[dim(base=.50), pool(.5,.66,.9,.2,a=.24), P('bed_sleep', .5, .74, .335, r=36, bx=.0, by=.06, seed=2)], trans='fade', fade=.25, vig=.55, sfx=[(.1,'pop',.35)]); CLK.pop()
# 14. утро
ad(T('n16')-.30, 'kitchen', ((.5,.50,1.06),(.56,.47,1.18)), sp=[plates, P('m_stretch', .31, .735, .44, r=46, bx=-.02, by=.055, seed=3), P('b_up', .62, .745, .27, r=32, by=.05, seed=2, flip=True, enter='right', t=.9)], fx=[sunray(.42), dust(26, a=.5)], trans='flash', vig=.25, sfx=[(0,'whoosh_big',.2)])
j_ = T('m2')-.22
ad(j_, 'kitchen', Z, sp=[P('M_joy', .5, 1.03, .66, r=82, by=.085, bx=.0, seed=3, shadow=False, talk=[(T('m2'),E('m2'))])], fx=[sunray(.35), dust(26, a=.55)], trans='punch', cy=.815, vig=.3)
g_ = T('n17')-.12
ad(g_, 'kitchen', ((.5,.47,1.10),(.5,.40,1.28)), sp=[P('M_joy', .5, 1.03, .66, r=88, by=.085, bx=.0, seed=3, shadow=False), lamp(.5,.285,.5,'#ffb347',.35,.12)], fx=[sunray(.3), dust(30, a=.6)], cy=.815, vig=.3, sfx=[(.05,'ding',.5)])
# 15. а теперь ты: все смотрят на зрителя, лампа над ним
ad(T('n18')-.25, 'yard', ((.5,.54,1.12),(.5,.55,1.2)), sp=[dim(base=.12), pool(.5,.68,.8,.16,a=.3), P('m_bags', .82, .70, .34, r=30, seed=3), P('granny_1', .17, .70, .30, r=29, seed=1), P('B_point', .5, .745, .34, r=46, bx=-.04, seed=2, shadow=False), drift(.735)], fx=[SN], vig=.4, sfx=[(0,'swish',.4)])
FL = [(E('n19')+.45,0),(E('n19')+.72,1),(E('n19')+1.15,0),(E('n19')+1.38,1),(E('n20')+.18,0),(E('n20')+.34,1)]
def you(c, F, sh, lt, dur):
    t = sh.t+lt; lv = level(t, FL); F.glow(c, 540, 700, 1150, '#ff9a34', .20*lv); bulb(c, F, 540, 640+(1-back(lt/.5))*-500, 150, lv, t, 2, .9, 1300)
ad(T('n19')-.18, 'yard', ((.5,.45,1.12),(.5,.42,1.22)), sp=[dim(FL,.62,base=.46), you], fx=[SN], vig=.6, sfx=[(0,'whoosh_big',.25),(.1,'hum',.20)]+[(q-T('n19')+.18,'click',.55 if s else .8) for q, s in FL])
MU = lambda m: [(m+'sitcom.mp3', 0, .8, T('n5')-.25, .55, .1, .5), (m+'lofi.mp3', 0, T('n5')-.2, T('n9')-.1, .5, .3, .6), (m+'story/m_dad.mp3', 0, T('n11')-.2, g_+.9, .8, 1.2, .5)]
