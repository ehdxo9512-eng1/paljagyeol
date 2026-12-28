var MJ_MOD=(a,n)=>((a%n)+n)%n;
var JO_HJ={甲:'갑',乙:'을',丙:'병',丁:'정',戊:'무',己:'기',庚:'경',辛:'신',壬:'임',癸:'계',子:'자',丑:'축',寅:'인',卯:'묘',辰:'진',巳:'사',午:'오',未:'미',申:'신',酉:'유',戌:'술',亥:'해',木:'목',火:'화',土:'토',金:'금',水:'수'};
function jo(w,a,b){const s=String(w).replace(/<[^>]*>/g,'').replace(/\s*\([^()]*\)\s*$/,'').trim();let c=s.slice(-1);c=JO_HJ[c]||c;const k=c.charCodeAt(0)-0xAC00;return w+(k>=0&&k<11172&&k%28?a:b);}
var MJ_S='甲乙丙丁戊己庚辛壬癸',MJ_B='子丑寅卯辰巳午未申酉戌亥';
var MJ_BE=[4,2,0,0,2,1,1,2,3,3,2,4],MJ_MAIN=[9,5,0,1,4,2,3,5,6,7,4,8];
var MJ_EL=['나무','불','흙','쇠','물'],MJ_ELH=['木','火','土','金','水'];
var MJ_ELN=i=>MJ_EL[i]+'('+MJ_ELH[i]+')';
var MJ_JEU=['를','을','을','를','을'],MJ_JI=['가','이','이','가','이'],MJ_JEU2=['는','은','은','는','은'];
var MJ_GN=['비견','겁재','식신','상관','편재','정재','편관','정관','편인','정인'];
var MJ_PIL=['년주','월주','일주','시주'];
/* 지장간: 12지지 → [여기, 중기, 정기] (한 개면 정기). 子癸 丑癸辛己 寅戊丙甲 卯乙 辰乙癸戊 巳戊庚丙 午丙己丁 未丁乙己 申戊壬庚 酉辛 戌辛丁戊 亥戊甲壬 */
var MJ_HID=[[9],[9,7,5],[4,2,0],[1],[1,9,4],[4,6,2],[2,5,3],[3,1,5],[4,8,6],[7],[7,3,4],[4,0,8]];
var MJ_HIDR=['정기','여기·중기·정기'];
/* 12운성: 장생지(甲亥 乙午 丙寅 丁酉 戊寅 己酉 庚巳 辛子 壬申 癸卯), 양간 순행·음간 역행 */
var MJ_WOLN=['장생','목욕','관대','임관','제왕','쇠','병','사','묘','절','태','양'];
var MJ_WB=[11,6,2,9,2,9,5,0,8,3];
function MJ_wolI(d,b){return MJ_MOD((b-MJ_WB[d])*(d%2===0?1:-1),12);}
function MJ_wol(d,b){return MJ_WOLN[MJ_wolI(d,b)];}
/* KASI 12절 절입시각 테이블: 1920~2100 각 해 12절(소한·입춘·경칩·청명·입하·망종·소서·입추·백로·한로·입동·대설)의
   KST 1월1일 0시부터 지난 분을 base36 4자리로. 원자료: 한국천문연구원 24기 입기 시각(1920-2100), 2026년 12월 17일 판. */
var MJ_JIE='06nh13f220hr2y2r3w8n4uwe5ttv6spy7ra38pb59mrhajqu05ta12kw1znl2x8l3veg4u255szj6rvj7qfm8ogn9lwxaiwb062t12ui1zxa2xia3vo54ubu5t996s5d7qpi8oql9m6xaj6b06cq134c20702xry3vxq4ule5tiu6sf07qz98p0f9mgsajg506mi13e220go2y1l3w7e4uv25tsh6soo7r8y8pa49mqhajpt05s512jp1zmc2x7a3vd64u0w5syd6ruj7qes8ofz9lweaivs062612tq1zwc2xh63vmw4uai5t7u6s3w7qo48opd9m5waj5f06bx133i20622xqu3vwh4uk15the6sdj7qxt8oz39mflajf206lj13d420fp2y0j3w674utt5tr86sng7r7q8p8y9mpeajot05ra12ix1zlk2x6f3vc44tzn5sww6rsx7qd48oeb9luraiu8060r12sf1zv52xg13vlr4u9a5t6k6s2l7qms8oo19m4kaj4306ak1325204q2xpk3vva4uiu5tg66sc97qwh8oxr9meaajds06k913bt20ed2xz63w4v4usg5tps6slw7r638p7a9mnqajn605pn12h91zjv2x4q3vai4ty55svk6rrq7qbx8od49ltjaisz05zg12r41ztq2xek3vk74u7p5t506s147qlc8oml9m33aj2l0692130p203a2xo23vto4uh65tei6sao7qv08owc9mcuajc906in13a520cp2xxj3w384uqv5toa6skj7r4x8p689mmrajm605ok12g21zik2x3d3v934twn5sty6rq17qab8obn9ls7airq05y712pr1zsa2xd13vin4u675t3j6rzp7qk08old9m20aj1m068412zm20222xmp3vs94ufs5td66s9f7qtu8ov99mbwajbh06i0139k20c02xwn3w244upk5tmw6sj37r3h8p4u9mlfajky05ng12f21zhm2x2d3v7y4tvf5ssr6roy7q9c8oaq9lrcaiqw05xe12p11zrl2xcc3vhv4u595t2g6ryi7qiu8oka9m0zaj0n067712ys201b2xlz3vrh4uev5tc36s867qsj8oty9manaja906gr138b20as2xvi3w144uon5tm06si77r2k8p3x9mkjajk405mm12e71zgq2x1g3v714tuh5srr6rnt7q828o9d9lpyaipk05w412ns1zqd2xb33vgl4u415t1b6rxg7qhr8oj59lzraizc065u12xe1zzw2xkk3vq34udj5taw6s757qrl8ot19m9oaj9806fo1376209m2xu93vzs4un85tkj6sgq7r158p2k9mj7ajiq05l512cn1zf32wzs3v5d4tsv5sq86rmf7q6u8o8b9lp0aiol05v312ml1zoz2x9k3vf14u2f5szp6rvv7qga8ohs9lykaiya064u12wd1zyr2xj93vol4ubx5t966s5d7qpu8orc9m83aj7q06ea135t20872xsr3vy64ulk5tix6sf77qzq8p189mhyajhk05k212bm1ze22wyp3v444trg5son6rkr7q558o6m9lndain105tl12l71znp2x8b3vdq4u115sy76rub7qeq8og99lx3aiws063c12uu1zx72xhr3vn64uaj5t7u6s427qok8oq49m6xaj6n06d6134o20702xrj3vwy4ukc5thm6sds7qy78ozo9mgeajg205im12a71zcm2wx73v2m4tq15snc6rjk7q408o5i9lm8ailw05sg12k11zmh2x703vcd4tzo5swx6rt57qdn8of79lw0aivq062a12tu1zw92xgr3vm34u9c5t6k6s2s7qnc8ooy9m5qaj5d06bu133b205o2xq83vvn4uj15tgd6sco7qx98oyx9mfqajfe05hv129a1zbn2ww63v1l4toy5sm76ric7q2t8o4f9llaail205rn12j51zlh2x5y3vb94tyj5svr6rry7qcf8oe29luzaiut061e12sw1zv52xfj3vks4u825t5e6s1p7qmc8oo09m4waj4p06ba132t20542xpi3vur4ui05tf86sbg7qvz8oxm9mefaje505gq128a1zap2wv73v0i4tnq5skx6rh57q1o8o3b9lk7aijy05qi12i21zkf2x4w3va64txe5suj6rqp7qb88ocx9ltvaitq060c12rv1zu62xel3vjt4u705t456s0b7qku8omh9m3daj35069q1317203i2xnx3vt84ugj5tdu6sa37qun8owa9md5ajcw05fh126z1z9b2wtr3uz24tmb5sjk6rfq7q078o1t9linaiif05p212gm1ziy2x3e3v8m4tvs5ssz6rp67q9q8obe9lsaais105yl12q11zsb2xco3vhw4u555t2f6rys7qji8olb9m29aj20068i12zw20242xmh3vrp4uey5tc76s8g7qt38ouu9mbrajbj05e1125g1z7p2ws23uxa4tkj5shr6re17pyn8o0f9lhgaiha05nw12fc1zhj2x1t3v6y4tu45srb6rnl7q898oa39lr6air505xt12pb1zri2xbp3vgr4u3u5t0z6rx97qhx8ojq9m0raj0m067912yr20102xla3vqe4udj5tar6s727qrs8otm9manajah05d3124l1z6w2wra3uwg4tjk5sgo6rcu7pxg8nz89lgaaig705mv12ef1zgq2x133v694ttb5sqd6rmi7q728o8v9lpyaipw05wk12o01zq82xai3vfn4u2t5t016rwb7qh08oiu9lzxaizu066h12xx20042xkf3vpk4ucs5ta06s697qqt8osj9m9iaj9d05c1123j1z5t2wq53uvb4tih5sfo6rbx7pwj8nya9lf8aif305lr12d91zfj2wzt3v4w4ts05sp76rli7q688o829lp4aip005vn12n41zpb2x9k3ven4u1q5syv6rv67qfw8ohr9lysaiym065512wj1zyp2xiy3vo34ub95t8h6s4u7qpm8orj9m8maj8g05az122c1z4g2woq3utv4th05se76rag7pv58nx19le5aie405ks12c81zec2wyi3v3j4tqk5snp6rjy7q4n8o6j9lnpainp05ud12ls1znu2x7w3vcu4tzv5sx36rth7qec8ogc9lxiaixg064312vj1zxn2xhr3vmq4u9r5t6x6s387qo08opw9m71aj6y059m12131z3a2wni3usi4tfh5scj6r8s7pti8nvf9lcmaicl05j912aq1zcv2wx13v1z4toy5sm06ria7q318o529lmbaime05t412kk1zmo2x6t3vbr4tyq5svt6rs17qcr8oep9lvwaivw062l12u01zw42xg93vl94u8a5t5g6s1r7qmi8oof9m5laj5k058911zp1z1v2wm13ur24te35sb86r7i7ps88nu49lbaaiba05i0129j1zbq2wvw3v0u4tnt5skv6rh47q1v8o3t9ll0aikz05rm12j11zl42x583va64tx65sud6rqs7qbp8odr9lv0aiuy061j12sw1zuy2xf23vk24u755t4c6s0p7qli8onj9m4raj4q057c11yq1z0s2wkw3upv4tcx5sa16r6c7pr58nt59lafaiah05h6128l1zal2wul3uzf4tmd5sji6rfw7q0s8o2w9lk8aike05r512il1zkm2x4l3v9d4tw95std6rpq7qam8oco9ltyaitz060p12s41zu72xe83vj24u5z5t326rzf7qkb8ome9m3oaj3p056d11xt1yzw2wk03uox4tbu5s8v6r547ppy8ns19l9dai9h05g8127o1z9s2wtu3uyp4tll5sik6rer7pzj8o1l9liyaij205ps12h51zj52x343v7y4tuw5ss06roc7q988obd9lspaist05zj12qw1zsw2xcv3vhq4u4q5t1v6ry87qj18ol19m2baj2d055311wj1yyl2wim3unh4tae5s7h6r3r7pol8nql9l7uai7x05en12631z852ws33uwv4tjp5sgr6rd57py38o099lhnaihr05og12fu1zhu2x1t3v6k4ttf5sqi6rmv7q7t8o9z9lrcaire05y112pc1zrb2xba3vg34u305t036rwg7qhe8ojl9m0zaj12053q11v21yx02wgy3ulr4t8n5s5p6r217pmy8np49l6kai6s05dl12501z6y2wqu3uvk4tid5sfe6rbp7pwl8nyq9lg6aige05n712el1zgi2x0c3v4z4trr5sou6rl97q6a8o8j9lpzaiq505ww12oa1zq92xa63vew4u1q5syt6rv77qg58oic9lzqaizv052m11u11yw32wg23uku4t7n5s4n6r0w7pls8nny9l5eai5l05cc123r1z5q2wpn3uub4th35se36rae7pvd8nxo9lf7aifg05m912dm1zfk2wzf3v454tqy5so06rkd7q5c8o7j9lozaip505vw12na1zp82x943vdu4u0p5sxr6ru57qf38oh99lyoaiyt051k11sy1yux2wet3ujj4t6d5s3f6qzs7pkr8nmy9l4eai4l05bd122s1z4s2wop3utd4tg55sd66r9j7pui8nwr9le8aiee05l312ce1zea2wy33v2r4tpi5sml6rj17q458o6i9lo0aio605uu12m31znx2x7q3vcf4tza5swe6rsu7qdw8og79lxqaixy050n11rz1ytu2wdn3uib4t545s256qyi7pjh8nlr9l3bai3l05ae121r1z3k2wn83urq4tee5sbe6r7t7psw8nva9lcxaida05k512bj1zdc2wx13v1j4to65sl76rhn7q2r8o549lmoaimx05tp12l31zmz2x6q3vba4txy5suw6rr97qcb8oeo9lw8aiwh04z911qm1ysj2wcd3ugx4t3l5s0h6qws7phs8nk59l1sai25058z120e1z2b2wm43uqp4tdc5sa96r6j7prh8ntt9lbgaibt05im129y1zbs2wvh3v014tmq5sjp6rg37q148o3h9ll3aile05s712jj1zld2x533v9o4twg5sti6rpx7qay8od99luraiv104xu11p91yr62way3ufk4t2a5rza6qvo7pgo8niy9l0hai0q057j11yw1z0r2wkh3uoy4tbk5s8j6r4z7pq58nsl9la9aiak05hb128m1zaf2wu43uyn4tlc5sid6rev7q028o2j9lk6aikf05r412id1zk42x3u3v8e4tv45ss56rol7q9q8oc69ltuaiu504ww11o61ypw2w9k3ue24t0p5rxp6qu47pf88nhq9kzhahzx056t11y51yzw2wji3unx4taj5s7i6r3x7pp28nrj9l9aai9p05gk127w1z9m2wt63uxj4tk35sh16rdi7pyr8o1a9lj0aije05q812hk1zjc2x2y3v7d4ttz5sqy6rnd7q8j8ob19lsrait404vy11nc1yp62w8w3udd4szz5rwv6qt77pea8ngq9kygahyv055r11x41yyw2wih3umv4t9e5s696r2l7pnq8nqa9l83ai8k05fh126t1z8j2ws43uwi4tj45sg26rci7pxo8o059lhvaii905p412gg1zi72x1u3v694tsw5spv6rma7q7e8o9u9lrhairu04uo11m11ynu2w7h3ubv4sye5rvb6qrp7pcu8nfb9kx1ahxg054b11vp1yxi2wh53ulj4t825s4z6r1f7pmm8np59l6wai7905e1125b1z702wqk3uuy4thi5seg6rax7pw68nys9lgkaigx05np12ew1zgk2x033v4i4tr45so46rkl7q5t8o8d9lq6aiql04tf11ko1ymd2w5x3uac4swx5rtw6qqc7pbi8ne19kvuahwc053811uj1yw62wfl3ujt4t685s346qzl7pkv8nnj9l5eai5x05cu12461z5t2wp93uth4tfx5scv6r9e7puq8nxe9lf7aifn05mi12dt1zfi2wz13v3d4tpu5smr6rj77q4g8o739loxaipd04s711ji1yl72w4r3u914svg5rs96qom7p9u8nch9kufahuz051w11t81yux2wef3uiq4t575s226qyh7pjp8nmc9l4aai4u05bq12301z4m2wo23usb4tet5sbq6r867ptg8nw39ldyaieh05ld12cn1zea2wxq3v1z4toi5slg6rhx7q368o5s9lnmaio404r011id1yk42w3n3u7y4sug5rrd6qnu7p938nbo9ktiahu0050x11s81ytw2wdb3uhi4t3w5s0q6qx77pik8nlb9l39ai3s05an121w1z3i2wmx3ur44tdk5sai6r717psg8nv79ld5aidn05kg12bn1zd82wwo3v0y4tnh5skf6rgw7q288o4x9lmwainf04qa11hj1yj32w2h3u6n4st15rpv6qma7p7k8nab9ksbahsz04zz11rb1ysw2wc83ugc4t2p5rzk6qw27phe8nk69l26ai2s059q12101z2l2wlx3uq04tcd5s976r5p7pr38ntv9lbuaice05ja12al1zc72wvk3uzp4tm25siw6rfc7q0n8o3e9lldaily04ov11g61yhu2w1b3u5j4srx5ror6ql57p6f8n959kr4ahrr04yp11q01yrk2waw3uf04t1b5ry36quh7pft8nil9l0nai1b058a11zk1z132wkd3uoh4tau5s7q6r497ppm8nsd9ladaiax05hu12931zao2wu13uy74tkn5shk6re37pzf8o259lk2aikm04ni11es1yge2vzr3u3u4sq55rmx6qje7p4r8n7j9kpjahq604x311oe1ypz2w9a3udd4szp5rwj6qt27pei8nhe9kzgai01056w11y21yzj2wit3umx4t9a5s666r2q7po78nr49l97ai9t05go127u1z9a2wsi3uwl4tiy5sfu6rcc7pxr8o0m9liqaijf04md11dm1yf32vyd3u2f4sos5rlo6qi77p3l8n6g9kokahpb04wc11nn1yp32w893uc64syd5rv56qrn7pd58ng29ky8ahz0056111xc1yyt2whz3ulw4t835s4w6r1g7pmz8npx9l82ai8q05fo126y1z8i2wrt3uvv4ti55sey6rbg7pww8nzs9lhxaiil04lk11cu1yee2vxo3u1p4snw5rkk6qgx7p2a8n569kndaho504v711mi1yo12w7a3uba4sxj5rua6qqq7pc58nf29kx9ahxz054z11w81yxo2wgw3ukx4t785s426r0l7pm18now9l71ai7p05eo125x1z7e2wql3uul4tgw5sdp6ra87pvm8nyg9lgjaih704k611bg1yd02vwa3u0b4smm5rjg6qg07p1g8n4c9kmfahn404u211la1ymr2w5x3u9v4sw25rsu6qpd7pax8ndx9kw4ahwu053r11uw1ywa2wff3ujb4t5j5s2d6qyy7pkj8nnl9l5sai6h05dd124h1z5u2wp03ut04tfb5sc76r8s7puc8nxc9lfkaigb04j911af1ybs2vuu3typ4sku5rhl6qe27ozk8n2k9kkuahlp04ss11k11ylf2w4g3u884sub5rr26qnn7p988ncb9kumahvf052f11to1yv12we43uhx4t415s0t6qxe7pj08nm39l4dai5505c4123c1z4q2wnu3uro4tds5sah6r6y7psg8nvh9ldraiel04hm118v1yac2vti3txe4sjk5rga6qcr7oy98n1a9kjlahkg04rj11is1yk52w373u704st45rpu6qmb7p7u8nax9kt9ahu5051811sh1ytt2wcu3ugm4t2q5rzh6qw27phm8nkn9l2xai3q05ar12201z3f2wmi3uqe4tcm5s9f6r617prl8num9lcuaidm04gn117w1y9c2vsg3tw94sic5rf16qbi7ox28n049kieahj904qa11hk1yiz2w223u5u4srx5rom6ql67p6t8n9z9kscaht5050411r81ysk2wbm3ufh4t1n5ryg6qv37pgr8njx9l2aai3405a212161z2g2wlg3upa4tbf5s876r4q7pqa8ntd9lbraicn04fp116w1y882vr83tv04sh45rdw6qah7ow38mz89khlahij04pn11gv1yi52w123u4p4sqq5rng6qk17p5q8n8x9krcahsa04zd11ql1yrw2wat3ueg4t0e5rx36qto7pfd8nik9l0yai1t058u12011z1d2wke3uo54ta85s6y6r3j7pp78nsd9lasaibo04ep115w1y782vq83tty4sfy5rcj6q8z7ouj8mxp9kg6ahh604oa11fj1ygu2vzr3u3f4spd5rm06qii7p458n7c9kptahqr04xt11oz1yq92w953ucv4syy5rvq6qsc7pe08nh69kzlai0h057j11yq1z002wiy3umn4t8o5s5d6r1w7pnh8nql9l8yai9u';
var MJ_J0=1920,MJ_J1=2100;
function MJ_jie(y,i){var s=MJ_JIE.substr((y-MJ_J0)*48+i*4,4);return Date.UTC(y,0,1)+parseInt(s,36)*60000-32400000;}
function MJ_sunLon(ms){var T=((ms+69e3)/864e5+2440587.5-2451545)/36525,L=280.46646+36000.76983*T+.0003032*T*T,M=(357.52911+35999.05029*T-.0001537*T*T)*Math.PI/180,C=(1.914602-.004817*T-.000014*T*T)*Math.sin(M)+(.019993-.000101*T)*Math.sin(2*M)+.000289*Math.sin(3*M);return MJ_MOD(L+C-.00569-.00478*Math.sin((125.04-1934.136*T)*Math.PI/180),360);}
/* guess(ms) 근처에서 태양황경 target(도)이 되는 절입 순간(UTC ms). 1920~2100은 KASI 표, 밖은 천문 계산식. */
function MJ_term(target,ms){
 var idx=Math.round(MJ_MOD(target-285,360)/30)%12;
 var ky=new Date(ms+32400000).getUTCFullYear(),best=null;
 for(var k=-1;k<=1;k++){var y=ky+k;if(y<MJ_J0||y>MJ_J1)continue;var t=MJ_jie(y,idx);if(best===null||Math.abs(t-ms)<Math.abs(best-ms))best=t;}
 if(best!==null)return best;
 for(var i=0;i<8;i++){var dd=MJ_MOD(target-MJ_sunLon(ms)+180,360)-180;ms+=dd/360*365.2422*864e5;}
 return ms;
}
function MJ_tz(tz,ms){var p={};for(var _i=0,_a=new Intl.DateTimeFormat('en-US',{timeZone:tz,hourCycle:'h23',year:'numeric',month:'numeric',day:'numeric',hour:'numeric',minute:'numeric',second:'numeric'}).formatToParts(new Date(ms)),i=0;i<_a.length;i++){p[_a[i].type]=+_a[i].value;}return Date.UTC(p.year,p.month-1,p.day,p.hour,p.minute,p.second)-Math.floor(ms/1000)*1000;}
function MJ_toUTC(y,m,d,h,mi,tz){var w=Date.UTC(y,m-1,d,h,mi);var u=w-MJ_tz(tz,w);return w-MJ_tz(tz,u);}
function MJ_god(d,s){return MJ_MOD((s>>1)-(d>>1),5)*2+((s-d)%2?1:0);}
/* 신살 1차 10종 */
var MJ_CHEON=[[1,7],[0,8],[11,9],[11,9],[1,7],[0,8],[1,7],[2,6],[5,3],[5,3]]; /* 천을귀인: 일간 기준 지지 */
var MJ_MUNCH=[5,6,8,9,8,9,11,0,2,3]; /* 문창귀인 */
var MJ_YANGIN=[3,2,6,5,6,5,9,8,0,11]; /* 양인 = 일간의 제왕지 */
var MJ_HONG=[6,8,2,7,4,4,10,9,0,8]; /* 홍염 */
function MJ_dohwa(b){return [2,6,10].indexOf(b)>=0?3:[8,0,4].indexOf(b)>=0?9:[11,3,7].indexOf(b)>=0?0:6;}
function MJ_yeokma(b){return [2,6,10].indexOf(b)>=0?8:[8,0,4].indexOf(b)>=0?2:[11,3,7].indexOf(b)>=0?5:11;}
function MJ_hwagae(b){return [2,6,10].indexOf(b)>=0?10:[8,0,4].indexOf(b)>=0?4:[11,3,7].indexOf(b)>=0?7:1;}
function MJ_woldeok(b){return [2,6,10].indexOf(b)>=0?2:[8,0,4].indexOf(b)>=0?8:[11,3,7].indexOf(b)>=0?0:6;} /* 월덕귀인 천간 */
function MJ_gong(c){var i=c.i60,b0=Math.floor(i/10)*10%12;return [(b0+10)%12,(b0+11)%12];}
function MJ_sinsal(c){
 var D=c.D,P=c.P,gong=MJ_gong(c),wd=MJ_woldeok(P[1][1]),per=[[],[],[],[]],all=[];
 function add(i,nm,short){if(per[i].indexOf(short)<0)per[i].push(short);if(all.indexOf(nm)<0)all.push(nm);}
 var yeo=MJ_dohwa(P[0][1]),yeo2=MJ_dohwa(c.DB),ym=MJ_yeokma(P[0][1]),ym2=MJ_yeokma(c.DB),hg=MJ_hwagae(P[0][1]),hg2=MJ_hwagae(c.DB);
 P.forEach(function(p,i){
  var s=p[0],b=p[1];
  if(MJ_CHEON[D].indexOf(b)>=0)add(i,'천을귀인','천을');
  if(MJ_MUNCH[D]===b)add(i,'문창귀인','문창');
  if(MJ_WB[D]===b)add(i,'학당귀인','학당');
  if(b===yeo||b===yeo2)add(i,'도화','도화');
  if(b===ym||b===ym2)add(i,'역마','역마');
  if(b===hg||b===hg2)add(i,'화개','화개');
  if(b===gong[0]||b===gong[1])add(i,'공망','공망');
  if(b===MJ_YANGIN[D])add(i,'양인','양인');
  if(b===MJ_HONG[D])add(i,'홍염','홍염');
  if(i!==2&&s===wd)add(i,'월덕귀인','월덕');
 });
 return {per:per,all:all};
}
/* 합충형파해(천간합·천간충, 지지 육합·삼합/반합·방합·충·형·자형·파·해) */
function MJ_rels(c){
 var P=c.P,out=[],seen={};
 function push(t){if(!seen[t]){seen[t]=1;out.push(t);}}
 var st=P.map(function(p){return p[0];}),br=P.map(function(p){return p[1];}),i,j;
 var HAP={0:5,5:0,1:6,6:1,2:7,7:2,3:8,8:3,4:9,9:4},SCH={0:6,6:0,1:7,7:1,2:8,8:2,3:9,9:3};
 var HAPN={0:'甲己',5:'甲己',1:'乙庚',6:'乙庚',2:'丙辛',7:'丙辛',3:'丁壬',8:'丁壬',4:'戊癸',9:'戊癸'};
 var SCHN={0:'甲庚',6:'甲庚',1:'乙辛',7:'乙辛',2:'丙壬',8:'丙壬',3:'丁癸',9:'丁癸'};
 for(i=0;i<P.length;i++)for(j=i+1;j<P.length;j++){
   if(HAP[st[i]]===st[j])push(HAPN[st[i]]+' 합');
   if(SCH[st[i]]===st[j])push(SCHN[st[i]]+' 충');
 }
 var CANON=[[0,1],[2,11],[3,10],[4,9],[5,8],[6,7],[0,6],[1,7],[2,8],[3,9],[4,10],[5,11],[2,5],[1,10],[10,7],[0,3],[0,9],[1,4],[3,6],[7,10],[0,7],[1,6],[3,4],[8,11],[9,10]];
 function pairName(a,b){for(var c=0;c<CANON.length;c++){var x=CANON[c][0],y=CANON[c][1];if((a===x&&b===y)||(a===y&&b===x))return MJ_B[x]+MJ_B[y];}return MJ_B[a]+MJ_B[b];}
 var TR3=[[0,1,'육합'],[2,11,'육합'],[3,10,'육합'],[4,9,'육합'],[5,8,'육합'],[6,7,'육합'],
   [2,5,'형'],[5,8,'형'],[2,8,'형'],[1,10,'형'],[10,7,'형'],[1,7,'형'],[0,3,'형'],
   [0,9,'파'],[1,4,'파'],[2,11,'파'],[3,6,'파'],[5,8,'파'],[7,10,'파'],
   [0,7,'해'],[1,6,'해'],[2,5,'해'],[3,4,'해'],[8,11,'해'],[9,10,'해']];
 for(i=0;i<P.length;i++)for(j=i+1;j<P.length;j++){
   var a=br[i],b=br[j];
   if(a===b){if([4,6,9,11].indexOf(a)>=0)push(MJ_B[a]+MJ_B[a]+' 자형');continue;}
   var lo=Math.min(a,b),hi=Math.max(a,b),ty=[];
   for(var k=0;k<TR3.length;k++)if(TR3[k][0]===lo&&TR3[k][1]===hi&&ty.indexOf(TR3[k][2])<0)ty.push(TR3[k][2]);
   if(MJ_MOD(a-b,12)===6)ty.push('충');
   if(ty.length)push(pairName(a,b)+' '+ty.join('·'));
 }
 var TRI=[[[8,0,4],'水局',[8,0,4]],[[11,3,7],'木局',[11,3,7]],[[2,6,10],'火局',[2,6,10]],[[5,9,1],'金局',[5,9,1]]];
 for(var t=0;t<TRI.length;t++){
   var bs=TRI[t][0],pr=bs.filter(function(x){return br.indexOf(x)>=0;});
   if(pr.length===3)push(pr.map(function(x){return MJ_B[x];}).join('')+' 삼합('+TRI[t][1]+')');
   else if(pr.length===2)push(pr.map(function(x){return MJ_B[x];}).join('')+' 반합('+TRI[t][1]+')');
 }
 var BANG=[[2,3,4,'木局'],[5,6,7,'火局'],[8,9,10,'金局'],[11,0,1,'水局']];
 for(var q=0;q<BANG.length;q++){
   var bb=BANG[q].slice(0,3);
   if(bb.every(function(x){return br.indexOf(x)>=0;}))push(bb.map(function(x){return MJ_B[x];}).join('')+' 방합('+BANG[q][3]+')');
 }
 return out;
}
/* 신강·신약 + 용신·희신·기신 (억부 + 조후 참고) */
function MJ_strength(c){
 var P=c.P,D=c.D,d=D>>1,mb=P[1][1],mbe=MJ_BE[mb];
 var nh=[0,0,0,0,0],ge=[0,0,0,0,0],sup=0,tot=0;
 P.forEach(function(p,i){
   var s=p[0],b=p[1],r;
   nh[s>>1]++;r=MJ_MOD((s>>1)-d,5);ge[r]+=1;tot+=1;if(r===0||r===4)sup+=1;
   var hid=MJ_HID[b];hid.forEach(function(h,k){
     nh[h>>1]++;
     var w=(hid.length===1?1:[.3,.5,1][k])*(i===1?2.5:1);
     r=MJ_MOD((h>>1)-d,5);ge[r]+=w;tot+=w;if(r===0||r===4)sup+=w;
   });
 });
 var ratio=sup/tot,str=ratio>=.55?0:ratio<=.4?2:1;
 /* 근거: 득령·통근·투간 */
 var relM=MJ_MOD(mbe-d,5);
 var ry=relM===0?'월령 득령('+MJ_B[mb]+'월 '+MJ_S[MJ_MAIN[mb]]+MJ_ELH[mbe]+')':relM===4?'월령 득생('+MJ_B[mb]+'월 '+MJ_S[MJ_MAIN[mb]]+MJ_ELH[mbe]+', 일간을 도와줌)':'월령 실령('+MJ_B[mb]+'월 '+MJ_S[MJ_MAIN[mb]]+MJ_ELH[mbe]+')';
 var tong=[],tou=[];
 P.forEach(function(p,i){
   var s=p[0],b=p[1],hid=MJ_HID[b],same=hid.filter(function(h){return (h>>1)===d;});
   if(same.length)tong.push(MJ_PIL[i].slice(0,1)+'지 '+MJ_B[b]+'('+same.map(function(x){return MJ_S[x];}).join('·')+')');
   if(i!==2&&((s>>1)===d||MJ_MOD((s>>1)-d,5)===4))tou.push(MJ_PIL[i].slice(0,1)+'간 '+MJ_S[s]+'('+((s>>1)===d?'비견':'인성')+')');
 });
 var reason=ry+' · '+(tong.length?'통근 '+tong.join('·'):'지지 통근 없음')+' · '+(tou.length?'투간 '+tou.join('·'):'천간 투간 없음');
 var label=str===0?'신강 경향':str===2?'신약 경향':'중화';
 var short=str===0?'나를 돕는 기운(비겁·인성)이 더 많고 월지에서 기운을 받아 기운이 넉넉한 편이에요.':str===2?'나를 돕는 기운보다 밖으로 쓰는 기운이 더 많아, 주변을 살피고 맞추는 편이에요.':'나를 돕는 기운과 밖으로 쓰는 기운이 비슷해, 상황에 맞춰 유연하게 움직이는 편이에요.';
 /* 조후 */
 var season=[5,6,7].indexOf(mb)>=0?'여름':[11,0,1].indexOf(mb)>=0?'겨울':[2,3,4].indexOf(mb)>=0?'봄':'가을';
 var johuEl=season==='여름'?4:season==='겨울'?1:null;
 var johuLine=season==='여름'?'조후 참고: 한여름 '+MJ_B[mb]+'월은 불이 왕성해 물(水)·습한 흙이 참고돼요.':season==='겨울'?'조후 참고: 한겨울 '+MJ_B[mb]+'월은 물이 차가워 불(火)·마른 흙이 참고돼요.':season==='봄'?'조후 참고: 봄 '+MJ_B[mb]+'월은 계절 기운이 자라는 때라 조후가 크게 기울지 않아요.':'조후 참고: 가을 '+MJ_B[mb]+'월은 서늘해 조후가 크게 기울지 않아요.';
 /* 용신 */
 var yong,why;
 if(str===0){
   var cand=[MJ_MOD(d+1,5),MJ_MOD(d+2,5),MJ_MOD(d+3,5)];
   yong=cand.reduce(function(a,e){return nh[e]<nh[a]?e:a;},cand[0]);
   why='내 기운이 두터운 편이라 내보내고 다스리는 기운(식상·재성·관성) 가운데 가장 적은 '+MJ_ELN(yong)+MJ_JEU[yong]+' 보태는 쪽으로 참고해요.';
 }else if(str===2){
   var inEl=MJ_MOD(d+4,5);
   yong=nh[inEl]>0?inEl:d;
   why='내 기운이 섬세한 편이라 나를 생해 주는 '+MJ_ELN(yong)+MJ_JEU[yong]+' 보태는 쪽으로 참고해요.';
 }else{
   if(johuEl!==null)yong=johuEl;
   else yong=[0,1,2,3,4].reduce(function(a,e){return nh[e]<nh[a]?e:a;},0);
   why=johuEl!==null?'기운은 고른 편이에요. 다만 태어난 계절이 한쪽으로 기울어 '+MJ_ELN(yong)+MJ_JEU[yong]+' 함께 참고해요.':'다섯 기운이 고른 편이라 가장 적은 '+MJ_ELN(yong)+MJ_JEU[yong]+' 살짝 보태면 좋아요.';
 }
 var conflict=johuEl!==null&&johuEl!==yong;
 if(conflict)why+=' 억부 기준으로는 '+MJ_ELN(yong)+', 조후 기준으로는 '+MJ_ELN(johuEl)+'. 두 기준이 갈리는 사주예요.';
 var whyShort=str===0?'가장 적은 '+MJ_ELN(yong)+MJ_JEU[yong]+' 보태는 쪽으로 참고해요.':str===2?'나를 생해 주는 '+MJ_ELN(yong)+MJ_JEU[yong]+' 보태는 쪽으로 참고해요.':(johuEl!==null?why:'가장 적은 '+MJ_ELN(yong)+MJ_JEU[yong]+' 살짝 보태면 좋아요.');
 var hui=MJ_MOD(yong+4,5),gi=MJ_MOD(yong+3,5);
 return {str:str,label:label,reason:reason,short:short,ratio:ratio,nh:nh,ge:ge,yong:yong,hui:hui,gi:gi,johuEl:johuEl,johuLine:johuLine,why:why,whyShort:whyShort,conflict:conflict,season:season};
}
  /* fix44: 8쪽 끝 초롱에 비춰 보기 — 문항·보기는 갈래(n)별 확정 문안. 고른 값은 화면 상태(a1,a2)에만 쓰고 저장·전송하지 않는다. */
  function choCard(n){
    var Q1=['타고난 결','남에게 보이는 모습','앞으로의 흐름','아직 잘 모르겠어요'];
    var Q2={love:['언제 인연이 닿을지','무엇을 조심할지','어떤 사람이 맞을지'],work:['언제 옮기면 좋을지','무엇을 조심할지','어떤 자리가 맞을지'],wealth:['언제 돈이 모일지','새기 쉬운 곳은 어디인지','어떤 방식이 맞을지'],relation:['언제 사람이 넓어질지','어떤 관계에서 조심하면 좋을지','누가 곁에 맞을지'],baby:['언제 마음이 편할지','무엇을 챙기면 좋을지','어떤 준비가 맞을지']}[n]||['언제 인연이 닿을지','무엇을 조심할지','어떤 사람이 맞을지'];
    var opt=function(a){return a.map(function(v){return '<button type="button" class="cho-opt" data-v="'+v+'" aria-pressed="false">'+v+'</button>';}).join('');};
    return '<div class="cho">'
      +'<h3 class="cho-t">초롱에 비춰 보기</h3>'
      +'<p class="cho-g">읽은 내용을 초롱에 한번 비춰 볼까요? 골라도 되고 넘겨도 돼요.</p>'
      +'<div class="cho-q" data-q="1"><p class="cho-qt"><span class="cho-n">Q1</span> 읽으면서 가장 고개가 끄덕여진 쪽은 어디였나요?</p><div class="cho-opts">'+opt(Q1)+'</div><button type="button" class="cho-skip" aria-pressed="false">넘기기</button></div>'
      +'<div class="cho-q" data-q="2" hidden><p class="cho-qt"><span class="cho-n">Q2</span> 지금 가장 알고 싶은 건 무엇인가요?</p><div class="cho-opts">'+opt(Q2)+'</div><button type="button" class="cho-skip" aria-pressed="false">넘기기</button></div>'
      +'<p class="cho-end" hidden></p>'
      +'</div>';
  }
  function choBind(){
    var root=m('strip')&&m('strip').querySelector('.cho'); if(!root)return;
    var qs=[].slice.call(root.querySelectorAll('.cho-q')),end=root.querySelector('.cho-end');
    var a1,a2; /* undefined=아직 답 안 함 · null=넘김 · 문자열=고른 보기 (화면 메모리에만 존재) */
    function paint(){
      qs.forEach(function(q){var k=+q.dataset.q,v=k===1?a1:a2;
        var opts=[].slice.call(q.querySelectorAll('.cho-opt'));
        opts.forEach(function(b){b.setAttribute('aria-pressed',(v&&b.dataset.v===v)?'true':'false');});
        var sk=q.querySelector('.cho-skip');sk.setAttribute('aria-pressed',v===null?'true':'false');
        q.classList.toggle('done',v!==undefined);q.classList.toggle('skipped',v===null);
      });
      qs[1].hidden=(a1===undefined);
      if(a2===undefined){end.hidden=true;end.textContent='';}
      else{end.hidden=false;end.textContent=a2?'고른 궁금증은 유료 풀이에서 더 깊이 이어져요.':'괜찮아요. 풀이는 그대로 이어져요.';}
    }
    root.addEventListener('click',function(e){
      var b=e.target.closest&&e.target.closest('.cho-opt,.cho-skip'); if(!b||!root.contains(b))return;
      var q=b.closest('.cho-q'),k=+q.dataset.q;
      var v=b.classList.contains('cho-opt')?b.dataset.v:null;
      if(k===1)a1=v;else a2=v;
      paint();
    });
    paint();
  }

/* fix44: 7쪽 계산 기준 — 실제 계산에 반영되는 보정 시각(평균태양시) 실값. 시각 모름이면 표시하지 않음 */
function mstCorr(t,b){
 if(!b||b.unknown||t&&t.unknown||!t||!t.local)return '';
 var d=t.local,p2=function(n){return (n<10?'0':'')+n;};
 var raw=p2(b.h)+':'+p2(b.mi),corr=p2(d.getUTCHours())+':'+p2(d.getUTCMinutes());
 var diff=Math.round((Date.UTC(d.getUTCFullYear(),d.getUTCMonth(),d.getUTCDate())-Date.UTC(b.y,b.m-1,b.d))/864e5);
 var pre=diff<0?'전날 ':diff>0?'다음 날 ':'';
 return ' <b class="mst-corr">· 태어난 시각 '+koTime(raw)+' <span class="mst-nw">→ '+(b.c&&b.c[0]?b.c[0]:'서울')+' 보정 '+pre+koTime(corr)+'</span></b>';
}
function MJ_chart(p){
 var y=p.y,m=p.m,d=p.d,h=p.h,mi=p.mi,unknown=p.unknown,tz=p.tz,lon=p.lon,male=p.male;
 if(unknown){h=12;mi=0;}
 var utc=MJ_toUTC(y,m,d,h,mi,tz);
 var loc=new Date(unknown?Date.UTC(y,m-1,d,12):utc+lon*24e4);
 var tFeb=MJ_term(315,utc),fy=new Date(tFeb+32400000).getUTCFullYear();
 var Y=utc<tFeb?fy-1:fy,yi=MJ_MOD(Y-4,60);
 var l=MJ_sunLon(utc),mo=Math.floor(MJ_MOD(l-315,360)/30);
 if(utc<MJ_term(315+30*MJ_MOD(mo,12),utc))mo=MJ_MOD(mo-1,12);
 else if(utc>=MJ_term(315+30*MJ_MOD(mo+1,12),utc))mo=MJ_MOD(mo+1,12);
 var ms=MJ_MOD((yi%5)*2+2+mo,10),mb=(mo+2)%12;
 var hh=loc.getUTCHours(),di=MJ_MOD(Math.floor((loc.getTime()+36e5)/864e5)+2440588+49,60),hb=Math.floor((hh+1)/2)%12;
 var P=[[yi%10,yi%12],[ms,mb],[di%10,di%12]];
 if(!unknown)P.push([MJ_MOD((di%5)*2+hb,10),hb]);
 var D=P[2][0],DB=P[2][1];
 var n=[0,0,0,0,0],nh=[0,0,0,0,0];
 P.forEach(function(p2){var s=p2[0],b=p2[1];n[s>>1]++;n[MJ_BE[b]]++;nh[s>>1]++;MJ_HID[b].forEach(function(x){nh[x>>1]++;});});
 var c={P:P,D:D,DB:DB,n:n,nh:nh,y:y,m:m,d:d,unknown:unknown};
 var gGod=MJ_god(D,MJ_MAIN[mb]),gNm=["건록격","양인격","식신격","상관격","편재격","정재격","편관격","정관격","편인격","정인격"][gGod],gyeok="월지 "+MJ_B[mb]+"의 정기 "+jo(MJ_S[MJ_MAIN[mb]]+"("+MJ_GN[gGod]+")","이","가")+" 드러나, 보는 법에 따라 "+gNm+"에 가깝다고 볼 수 있어요. 격은 타고난 틀이라는 뜻이고, 보는 기준마다 조금씩 달라요.";
 var st=MJ_strength(c);
 var i60=0,k;for(k=0;k<60;k++)if(k%10===D&&k%12===DB){i60=k;break;}
 var wols=P.map(function(p2){return MJ_wol(D,p2[1]);});
 var sinsal=(function(){c.i60=i60;return MJ_sinsal(c);})();
 c.rels=MJ_rels(c);
 var fwd=(yi%2===0)===male,prev=315+mo*30;
 var remain=30-MJ_MOD(l-prev,360);
 var guess=utc+(fwd?1:-1)*(fwd?remain:MJ_MOD(l-prev,360))*864e5;
 var jie=MJ_term(MJ_MOD(fwd?prev+30:prev,360),guess);
 var start=Math.max(1,Math.round(Math.abs(jie-utc)/864e5/3));
 var mi60=0;for(k=0;k<60;k++)if(k%10===ms&&k%12===mb){mi60=k;break;}
 var luck=[];for(k=0;k<8;k++){var a=MJ_MOD(mi60+(fwd?1:-1)*(k+1),60);luck.push({age:start+10*k,year:y+start+10*k,s:a%10,b:a%12});}
 return {P:P,D:D,DB:DB,n:n,nh:nh,g:st.ge,ratio:st.ratio,str:st.str,help:st.yong,luck:luck,utc:utc,local:loc,y:y,m:m,d:d,unknown:unknown,
  i60:i60,wols:wols,sinsal:sinsal,rels:c.rels,st:st,hui:st.hui,gi:st.gi,yongWhy:st.why,johuLine:st.johuLine,conflict:st.conflict,gyeok:gyeok};
}
/* 명식표 HTML (무료 다크/금빛 · 유료 종이 톤 공통 마크업, CSS는 각 파일에서) */
