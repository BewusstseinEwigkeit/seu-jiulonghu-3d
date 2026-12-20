import * as T from 'three'

const vert=/*glsl*/`
attribute vec2 tag;
attribute vec2 bounced;
attribute vec3 placement;
varying vec2 lightUV;
#ifdef TREE
 varying vec4 crown;
#endif
uniform sampler2D pal;
varying vec2 tex;
varying vec3 pw;
varying vec3 nw;
varying vec3 albedo;
varying vec4 property;
varying float variety;
void main(){
 mat4 m=modelMatrix;
 #ifdef USE_INSTANCING
 m=m*instanceMatrix;
 #endif
 int id=int(tag.x+.5);
 albedo=texelFetch(pal,ivec2(0,id),0).rgb;
 property=texelFetch(pal,ivec2(1,id),0);
 property.z*=7.96875;
 property.w*=255.;
 variety=tag.y*.67+.33*fract(sin(dot(m[3].xyz,vec3(.38663,1.42,5.832)))*315.9248);
 #ifdef POTHOS
   variety=tag.y;
 #endif
 lightUV=bounced;
 #ifdef USE_INSTANCING
   lightUV.x+=placement.x*floor((m[3].x-placement.y)*placement.z+.5);
 #endif
 #ifdef TREE
    crown=vec4(position,fract(sin(dot(m[3].xy,vec2(8.371,64.217)))*714.62));
 #endif
 tex=uv;
 pw=(m*vec4(position,1.)).xyz;
 nw=normalize(mat3(m)*normal);
 gl_Position=projectionMatrix*viewMatrix*vec4(pw,1.);
}`
const shadowVert=/*glsl*/`
varying vec2 tex;
void main(){
 vec4 v=vec4(position,1.);
 #ifdef USE_INSTANCING
 v=instanceMatrix*v;
 #endif
 tex=uv;gl_Position=projectionMatrix*modelViewMatrix*v;
}`
const shadowFrag=/*glsl*/`
varying vec2 tex;
uniform sampler2D image;
void main(){
 #ifdef CUT
 if(texture(image,tex,-.44).a<.22)discard;
 #endif
 gl_FragColor=vec4(1.);
}`
const skybox=/*glsl*/`
uniform sampler2D env;
uniform float twilight;
uniform float ev;
uniform vec3 sun;
float hash2(vec2 p){
 vec3 p3=fract(vec3(p.xyx)*.1031);
 p3+=dot(p3,p3.yzx+33.33);
 return fract((p3.x+p3.y)*p3.z);
}
float noise2(vec2 p){
 vec2 i=floor(p),r=fract(p);r=r*r*(3.-2.*r);
 return mix(mix(hash2(i),hash2(i+vec2(1,0)),r.x),mix(hash2(i+vec2(0,1)),hash2(i+1.),r.x),r.y);
}
vec3 skyColor(vec3 dir,float lod,bool horizon){
 vec3 d=normalize(dir);
 float az=atan(d.y,d.x)*.15915494+.9585;
 float h=asin(clamp(d.z,-1.,1.))*.31830989;
 float skyV=horizon?.053+.892*max(h,.0):h;
 vec3 color=textureLod(env,vec2(az,.5+min(skyV,.4998)),lod).rgb;
 if(horizon){
    float haze=1.-smoothstep(.005,.095,h);
    color=mix(color*vec3(.991,1.019,1.086),vec3(1.069,1.194,1.273),haze*.824);
    color+=vec3(1.,.805,.511)*pow(max(0.,dot(d,sun)),15.)*.256;
 }
 if(twilight>.5){
    vec3 mist=vec3(.157,.217,.334);
    float a=horizon?1.-smoothstep(.003,.083,h):0.;
    color=mix(color*vec3(.137,.184,.249),mist,.732*a);
 }
 return min(color,vec3(7.));
}
vec3 film(vec3 x){
 x=max(vec3(0.),x*ev);
 x=(x*(2.24*x+.13))/(x*(2.19*x+.684)+.177);
 return pow(clamp(x,0.,1.),vec3(.45455));
}`
const frag=/*glsl*/`
precision highp sampler2DArray;
precision highp sampler3D;
uniform sampler3D field;
uniform sampler2DArray contactMap;
uniform sampler2D transport;
varying vec2 lightUV;
#ifdef TREE
 varying vec4 crown;
#endif
uniform float mirrorZ;
uniform sampler2D windowMap;
#ifdef GLASS
uniform sampler2D caseMap;
uniform sampler2D paneBackground;
uniform mat4 paneVP;
uniform float paneForward;
uniform vec3 caseVisible;
uniform mat4 caseEnd;
uniform float caseEndX;
uniform mat4 caseNeg;
uniform mat4 casePos;
#endif
uniform vec4 windowPlane;
uniform mat4 windowClip;
uniform float windowMix;
uniform sampler2D street;
precision highp sampler2DShadow;
uniform sampler2DArray maps;
uniform sampler2D image;
uniform sampler2D planar;
uniform mat4 mirrorClip;
uniform float reflecting;
uniform float clockT;
uniform mat4 localShadow;
uniform mat4 landShadow;
uniform sampler2DShadow localDepth;
uniform sampler2DShadow studyMap;
uniform samplerCube studyEnvironment;
uniform mat4 studyLight;
uniform float studyReady;
uniform sampler2DShadow landDepth;
uniform vec2 invRes;
uniform vec3 viewEye;
varying vec2 tex;
varying vec3 pw;
varying vec3 nw;
varying vec3 albedo;
varying vec4 property;
varying float variety;
`+skybox+`
float sat(float a){return clamp(a,0.,1.);}
vec3 scan(vec2 uv,float layer){return texture(maps,vec3(uv,layer)).rgb;}
float grey(vec2 uv,float layer){return dot(scan(uv,layer),vec3(.24,.63,.13));}
float strip(float v,float thick){
 float a=fwidth(v);
 return (1.-smoothstep(thick*.51,thick*.5+a*.91,abs(fract(v+.5)-.5)))*min(1.,thick/max(.00001,a));
}
float shadowPCF(sampler2DShadow texD,vec3 p,float dx){
 vec2 t=vec2(.373,.763)*dx;
 vec2 s=vec2(-t.y,t.x);
 return (texture(texD,p)*2.+texture(texD,p+vec3(t,0.))+texture(texD,p-vec3(t,0.))+
         texture(texD,p+vec3(s,0.))+texture(texD,p-vec3(s,0.)))/6.;
}
float studyShadow(vec3 pos,vec3 norm){
 vec3 q=(studyLight*vec4(pos+norm*.0021,1.)).xyz*.5+.5;
 float outer=max(abs(q.x-.5),abs(q.y-.5));
 if(outer>.492||q.z<.0||q.z>1.)return 1.;
 float sum=0.;
 q.z-=.00032;
 // ANGLE's D3D11 comparison sampler expects constant taps at divergent pixels.
 ${Array.from({length:11},(_,i)=>{
    const theta=.577+2.39996*i,rad=.00129*Math.sqrt(i)
    return 'sum+=texture(studyMap,q+vec3('+(Math.cos(theta)*rad).toFixed(8)+','+(Math.sin(theta)*rad).toFixed(8)+',0.));'
 }).join('\n')}
 return mix(sum/11.,1.,smoothstep(.41,.49,outer));
}
vec3 localReflection(vec3 p,vec3 r,float level){
  vec3 t=max((vec3(35.712,13.549,14.904)-p)/r,(vec3(44.103,23.62,18.582)-p)/r);
  vec3 hit=p+r*min(t.x,min(t.y,t.z))-vec3(40.084,17.19,16.261);
  return textureLod(studyEnvironment,hit,clamp(level,.0,7.)).rgb;
}
float sunlight(vec3 pos,vec3 norm){
 float slope=1.-abs(dot(norm,sun));
 vec3 p=(localShadow*vec4(pos+norm*(.014+.034*slope),1.)).xyz*.5+.5;
 float inside=max(abs(p.x-.5),abs(p.y-.5));
 float value=1.;
 if(inside<.452&&p.z>.001&&p.z<.999){
   p.z-=.000042;
   value=shadowPCF(localDepth,p,invRes.x*1.45);
 }else{
 vec3 b=(landShadow*vec4(pos+norm*(.046+.128*slope),1.)).xyz*.5+.5;
 if(max(abs(b.x-.5),abs(b.y-.5))<=.498&&b.z>=.001&&b.z<=.999){
 b.z-=.000172;
 value=shadowPCF(landDepth,b,invRes.y*1.34);
 }}
 return value;
}
float roomFactor(vec3 p){
 vec3 b=vec3(abs(p.x),abs(p.y-48.28),p.z);
 float hall=min(61.97-b.x,44.816-b.y);
 float side=min(95.98-b.x,16.282-b.y);
 float gap=min(min(b.x-12.55,44.55-b.x),24.49-b.y);
 float indoor=max(min(min(hall,19.8-b.z),-gap),min(side,14.8-b.z));
 return smoothstep(-.117,1.489,indoor);
}
float floorLevel(float z){
 return z<-.007?-5.56:z<4.9?0.:z<9.89?4.91:z<14.866?9.9:14.88;
}
vec3 fresnel(vec3 rgb,float metal,float nv){
 vec3 f0=mix(vec3(.045),rgb,metal);
 return f0+(1.-f0)*pow(1.-nv,5.);
}
float gauss(float x,float a){return exp(-x*x*a);}
vec3 toScene(vec3 surface){
 vec3 x=pow(surface,vec3(2.2));
 vec3 B=.13-.684*x;
 vec3 A=max(vec3(.01),2.24-2.19*x);
 return (sqrt(B*B+.708*x*A)-B)/max(vec3(.03),2.*A*ev);
}
void main(){
 vec3 p=pw,eye=cameraPosition,view=eye-p;
 float dist=length(view);
 vec3 v=view/max(.00001,dist);
 vec3 N=normalize(nw);
 if(!gl_FrontFacing)N=-N;
 vec3 ori=N;
 vec3 c=albedo;
 int typ=int(property.w+.5);
 float metal=property.y,rough=property.x,emit=property.z;
 float floorZ=floorLevel(p.z+.036);
 bool auditorium=p.x>65.861&&p.x<91.994&&abs(p.y-48.28)<11.774&&p.z>4.897&&p.z<14.393;
 if(auditorium&&p.x<86.969)floorZ=4.91;
 float room=roomFactor(p);
 vec3 fieldUV=(p+N*.48-vec3(-112.,-36.,-7.2))/vec3(224.,160.,35.2);
 float border=max(max(abs(fieldUV.x-.5),abs(fieldUV.y-.5)),max(0.,fieldUV.z-.5));
 vec4 probe=mix(texture(field,clamp(fieldUV,vec3(.001),vec3(.999))),vec4(.845,0.,.0,.0),smoothstep(.45,.494,border));
 float sky=smoothstep(.002,.857,probe.r);
 float lampLight=probe.g;
 float ao=clamp(1.-max(0.,probe.b-.11)*.713-max(0.,probe.a-.18)*.396,.33,1.);
 if(property.z>1.31&&property.z<1.42&&twilight<.5)emit=.047;
 float height=p.z-floorZ;
 vec3 an=abs(N);
 bool flatTop=an.z>.715;
 vec2 coord=flatTop?p.xy:an.x>an.y?p.yz:p.xz;
 float f=variety-.49;
 float fine=1.-smoothstep(16.,82.,dist);
 float matAO=1.;
 float alpha=1.;
 #ifdef CUT
   vec4 cut=texture(image,tex,-.36);
   #ifdef LABEL
    if(cut.a<.3)discard;
    c=cut.rgb;emit=.202;metal=0.;
   #elif defined(PROJECTED)
    vec2 edge=min(tex,1.-tex);
    float vignette=1.-.51*dot(tex-.5,tex-.5);
    c=mix(vec3(.171,.163,.178),cut.rgb*vec3(.87,.965,1.01),.89*vignette);
    c*=.971+.058*hash2(floor(tex*vec2(1152.,768.)));
    emit=(.984+twilight*.764)*(.5+.5*smoothstep(.0,.015,min(edge.x,edge.y)));
    rough=.62;metal=.0;
   #elif defined(PORCELAIN)
    typ=30;
    c=cut.rgb*vec3(.979,1.013,1.025);
    rough=.126;metal=.021;
   #elif defined(ART)
    c=mix(cut.rgb,vec3(.833,.81,.753),.066)*(albedo.r>.95?.973:albedo.r>.84?.926:.871);
    c*=.995+.048*(grey(coord*3.7,10.)-.5);rough=.56;metal=0.;
    if(p.z>14.88&&p.x>17.41&&p.y<23.78){
        float weave=noise2(coord*vec2(427.,856.))-.5;
        float ridge=noise2(coord*vec2(27.,78.))-.5;
        float ink=1.-dot(c,vec3(.22,.65,.13));
        c*=1.025+.141*weave+.079*ridge;
        rough=.747-ink*.355;emit=.0;
    }
   #else
    if(cut.a<.185)discard;
    c=cut.rgb;
    c*=vec3(.826+.357*f,.881+.206*f,.791+.125*f)*(.936+.143*f);
    #ifdef POTHOS
      float ageLeaf=variety;
      float fieldLeaf=noise2(p.xy*10.4+vec2(.749,1.065)*p.z);
      float brown=noise2(291.*(p.xy+.551*p.z));
      float vine=smoothstep(.286,.615,dot(cut.rgb,vec3(.228,.607,.165)));
      c=mix(cut.rgb,vec3(.252,.367,.211),vine*mix(.725,.21,ageLeaf));
      c*=mix(vec3(.715,.927,.741),vec3(1.102,1.05,.831),ageLeaf)*(.831+.309*fieldLeaf);
      c=mix(c,vec3(.412,.309,.153),smoothstep(.79,.917,brown)*smoothstep(.651,.932,fieldLeaf)*.584);
      vec3 tn=scan(vec2(tex.x,1.-tex.y),19.)*2.-1.;
      vec2 aa=dFdx(tex),bb=dFdy(tex);
      vec3 tangent=bb.y*dFdx(p)-aa.y*dFdy(p);
      vec3 side=aa.x*dFdy(p)-bb.x*dFdx(p);
      float scaleK=inversesqrt(max(1.e-18,max(dot(tangent,tangent),dot(side,side))));
      N=normalize(N+.78*scaleK*(tn.x*tangent+tn.y*side));
      rough=grey(vec2(tex.x,1.-tex.y),20.);
    #endif
    #ifdef TREE
      float scatter=smoothstep(14.,54.,dist);
      N=normalize(mix(N,N*.6+vec3(.02,.04,.47),scatter));
      float mantle=smoothstep(1.41,4.27,crown.z+.293*length(crown.xy));
      float pair=noise2(p.xy*.616+vec2(.617,-.352)*p.z);
      float age=crown.w;
      vec3 growth=mix(vec3(1.189,1.104,.814),vec3(.924,1.013,1.034),age);
      c*=mix(vec3(1.),vec3(1.071,1.123,.997),scatter)*growth;
      c*=(.718+.394*mantle)*(.892+.206*pair);
      c+=vec3(.059,.052,.004)*smoothstep(.663,.838,pair)*(.41+age*.76);
    #endif
   #endif
 #elif defined(GLASS)
    if(!gl_FrontFacing)discard;
    bool exhibit=p.x>21.03&&p.x<35.84&&p.y>13.54&&p.y<20.1&&p.z>15.1&&p.z<17.85&&albedo.r>.922;
    float micro=exhibit?(grey(coord*.534,10.)-.381)*.221:grey(coord*.179,10.)-.387;
    N=normalize(N+vec3(.025*micro,.016*micro,.006*micro)+vec3(f*.004));
 #elif defined(WATER)
    vec2 uv=p.xy;
    float ripple=grey(uv*vec2(.057,.244)+clockT*vec2(.0024,-.00531),2.)-.43;
    vec2 n=scan(uv*vec2(.072,.319)+clockT*vec2(-.0026,.005),11.).xy-.5;
    vec2 s=scan(uv.yx*vec2(.149,.036)+clockT*.001,11.).xy-.5;
    float crest=sin(dot(p.xy,vec2(-.618,2.694))+.11*clockT+5.11*noise2(uv*.136));
    float shortWave=sin(dot(p.xy,vec2(2.83,28.79))+.29*clockT+5.76*noise2(uv*.839));
    float gust=.643+.572*noise2(uv*.132);
    vec2 delta=vec2(.027,.056)*crest+.0173*shortWave;
    N=normalize(vec3((n*.293+s*.141+vec2(.047,.119)*ripple+delta)*gust,1.));
 #else
    c*=1.+.056*f;
    if(typ==1){
      vec2 uv=coord+vec2(variety*7.68);
      float s=grey(uv*.57,0.);
      float grime=grey(coord*vec2(.421,.223),1.)-.447;
      float grit=grey(coord*3.751,2.)-.46;
      c*=1.+grit*.268*fine+grime*.268+(s-.388)*.369;
      // The broad stair has pale nosings and porous, rain-streaked risers.
      bool stair=abs(albedo.r-.71765)<.001||abs(albedo.r-.77255)<.001;
      if(stair){
         float u=an.x>.67?p.y:p.x;
         float stain=noise2(vec2(u*4.173,1.846*p.z))+noise2(vec2(17.1*u,p.z*4.853))*.482;
         float joint=grey(vec2(.784*u,p.z*.74),1.);
         float runoff=smoothstep(.38,1.389,stain-.614*joint+.187);
         if(!flatTop&&albedo.r<.745){
             c*=vec3(.914,.934,.956)*(.994-.47*runoff+.133*f);
             c*=.907+.113*smoothstep(.017,.216,tex.y);
         }else c*=vec3(.989,.993,1.)*(.997-.103*runoff+.066*f);
      }
      if(!flatTop&&!stair){
         float high=abs(p.z+.001);
         float streaks=noise2(coord*vec2(7.67,.75));
         float deposited=gauss(p.z+5.553,.72)+.46*gauss(high,1.16)+.293*gauss(p.z-19.884,.887);
         c*=1.-.163*smoothstep(.15,.933,streaks)*deposited;
      }
      if(!flatTop&&albedo.r>.55){
        float seam=max(strip(coord.y/1.004,.007),strip(coord.x/1.58,.003));
        c*=1.-seam*.244;
        float streak=grey(coord*vec2(1.22,.324),10.)-.462;
        c*=1.+streak*(.18+.51*exp(-abs(p.z+5.58)*1.263));
      }
      rough+=grit*.132;
    }else if(typ==3&&flatTop){
      vec2 uv=tex*vec2(7.,14.);
      float joints=max(strip(uv.x,.026),strip(uv.y,.053));
      c=mix(c*vec3(.76,.79,.89),vec3(.75,.751,.746),.52*joints);
      if(p.z>20.31&&albedo.b<.353){
        float bus=strip(tex.x*14.,.036);
        c*=vec3(.925,.934,.978)*(.86+.266*variety+.089*noise2(coord*.371));
        c+=vec3(.077,.078,.081)*bus;
        float weather=grey(coord*vec2(.679,.319)+variety*2.,10.);
        rough=.208+.153*(weather-.303)+.038*variety;
        c*=1.+(weather-.32)*.408;
      }
    }else if(typ==4||typ==10){
      float mod1=grey(coord*.357,typ==4?8.:2.);
      float tilew=typ==4?1.112:1.31;
      vec2 uv=coord/vec2(tilew,tilew*.676);
      float joint=max(strip(uv.x,.006),strip(uv.y,.007));
      float tile=hash2(floor(uv));
      float dirt=grey(coord*.492,1.)-.476;
      c*=.978+.076*(tile-.5)+.18*(mod1-.474)+.129*dirt-joint*.334;
      c*=.97+.058*noise2(coord*.31);
      rough+=dirt*.24+joint*.235;
      if(typ==10){
         float capillary=grey(coord*vec2(.0963,.134),1.)-.437;
         float blend=grey(coord*vec2(.721,.833),0.)-.435;
         float scratches=grey(coord*3.3,10.)-.31;
         vec3 veins=scan(coord*.143+vec2(.54,.38)*tile,2.)-vec3(.447,.448,.449);
         c*=vec3(.963,.967,.963)+veins*.264+.374*capillary+.295*blend+.276*fine*scratches;
         c*=.97+.052*(noise2(coord*.135)-.39)+.021*tile;
         rough=clamp(rough+capillary*.52+scratches*.241,.331,.768);
         N=normalize(N+vec3((scan(coord*.461,12.).xy-.5)*fine*.126,0.));
      }
    }else if(typ==19||typ==20){
      vec2 size=flatTop?vec2(1.286,1.039):vec2(1.766,.877);
      vec2 q=(coord+vec2(.1,.0))/size;
      float joints=max(strip(q.x,.00133),strip(q.y,.00175));
      float mixTone=.52*grey(coord*.414,8.)+.32*grey(coord*.167,10.)+.16*noise2(coord*19.)-.482;
      float stone=grey(coord*vec2(.346,1.287),2.)-.43;
      c*=.996+.023*hash2(floor(q))+.201*mixTone+.071*stone-joints*(typ==20?.063:.136);
      rough+=.149*mixTone+joints*.137;
      if(flatTop)N=normalize(N+vec3((scan(coord*1.34,12.).rg-.5)*.013,0.));
    }else if(typ==23){
      float band=fract((p.z-.052)/.489);
      c*=.931+.069*grey(coord*.831,3.);
      emit=.317+.652*gauss(band-.39,25.17);
    }else if(typ==22){
      c*=.883+.188*grey(coord*3.39,6.)+.085*noise2(coord*39.);
      c+=vec3(.116,.11,.089)*pow(1.-abs(dot(v,N)),2.18);
    }else if(typ==21){
      c*=.978+.056*grey(coord*.36,10.)+.014*(noise2(coord*16.)-.5);
      if(albedo.g<.24)c*=vec3(1.27,1.09,1.05)*(.842+.253*smoothstep(.11,3.7,p.z));
    }else if(typ==29){
      float grain=noise2(vec2((p.x+p.y)*37.,p.z*1046.))-.48;
      c*=.94+.29*grain+.089*(grey(coord*4.64,10.)-.32);
    }else if(typ==25){
      // Absorptive panel, 603 mm modules with 16.2 mm centres.
      vec2 holes=coord/.0162;
      float div=max(strip(coord.x/.603,.004),strip(coord.y/.603,.004));
      float aa=length(fwidth(holes));
      float punch=1.-smoothstep(.109-.27*aa,.161+.46*aa,length(fract(holes)-.5));
      punch=mix(punch,.061,smoothstep(.277,.91,aa));
      float dye=grey(coord*.22,10.)-.32;
      c*=(.963+.016*hash2(floor(coord/.603))+.19*dye)*vec3(1.012,1.011,1.023);
      c*=1.-.528*punch-.207*div;
    }else if(typ==26){
      float wash=grey(coord*.466,10.)-.318;
      float grain=grey(coord*3.89,2.)-.445;
      float plaster=noise2(coord*390.)-.5;
      c*=.952+.23*wash+.127*grain+.064*plaster;
      rough=.682+.24*wash;
    }else if(typ==27){
      vec2 cell=(coord+vec2(.35,.22))*1.25;
      float tile=hash2(floor(cell));
      vec2 st=coord*.572;
      vec3 chips=scan(st,8.)-vec3(.537,.426,.341);
      float cut=max(strip(cell.x,.0033),strip(cell.y,.0033));
      float lip=max(strip(cell.x,.0079),strip(cell.y,.0079));
      float grime=grey(coord*.414,2.)-.445;
      float variation=grey(coord*.529+tile,18.)-.287;
      float speck=(noise2(coord*305.)-.5)*fine;
      c*=vec3(.966,.982,.989)+chips*.598+.134*grime+.126*speck-.337*cut-.043*lip;
      c*=.959+.079*tile;
      rough=clamp(.262-.336*grime+.056*speck+.309*cut+.107*lip+variation,.146,.649);
      vec2 edge=fract(cell+.5)-.5;
      vec2 slope=sign(edge)*(1.-smoothstep(vec2(.0017),vec2(.0043),abs(edge)));
      N=normalize(N+vec3((scan(st*2.23,12.).xy-.5)*.037-.085*slope*lip,0.));
    }else if(typ==31){
      // Timber has its own longitudinal axis on each cut. Transform the
      // measured pore map together with its diffuse grain at each joint.
      bool upright=abs(albedo.r-.451)<.002||abs(albedo.r-.6941)<.002||
          abs(albedo.r-.749)<.002||abs(albedo.r-.31)<.002;
      bool diagonal=abs(albedo.r-.5294)<.002||abs(albedo.r-.5098)<.002;
      bool edgeFrame=abs(albedo.r-.2196)<.002;
      vec2 axis=upright?vec2(p.x+p.y,p.z):diagonal?vec2(p.x,.829*abs(p.y-16.777)-.559*p.z):
                edgeFrame?vec2(.137*p.y+p.z,p.x+p.y):vec2(p.y+.863*p.z,p.x);
      vec2 wood=axis*vec2(.971,.465)+variety*vec2(.618,.51);
      float wave=noise2(wood*vec2(11.73,3.71))-.5;
      wood.x+=.013*wave;
      float grain=grey(wood,3.)-.494;
      float pores=grey(wood,17.)-.534;
      vec2 relief=scan(wood,13.).xy-.5;
      float streak=noise2(wood*vec2(352.,41.))-.5;
      c*=.946+grain*1.61+pores*.208+wave*.126+streak*.117;
      if(albedo.g<.594&&albedo.r>.419)c=mix(c,vec3(dot(c,vec3(.28,.62,.10))),.148)*vec3(.935,.973,1.043);
      if(albedo.g>.594)c=mix(c,vec3(dot(c,vec3(.226,.663,.111))),.162)*vec3(1.039,.983,.965);
      rough=clamp(.241+.36*pores+.137*wave+.069*streak,.127,.437);
      vec3 dn=flatTop?vec3(relief.yx,.0):an.x>an.y?vec3(.0,relief):vec3(relief.y,.0,relief.x);
      N=normalize(N+dn*.541);
    }else if(typ==33){
      // A single frosted lens behind the cutoff ring. Incident angle and
      // radial falloff remain valid for all three mirror cameras.
      float facing=pow(abs(dot(v,ori)),2.15);
      emit*=mix(1.,.512,smoothstep(.206,.498,length(tex-.5)))*mix(.126,1.,smoothstep(.044,.913,facing));
    }else if(typ==34){
      float rim=mix(1.,.352,smoothstep(.173,.5,abs(tex.y-.499)));
      float endcap=mix(1.,.289,smoothstep(.452,.4999,abs(tex.x-.5)));
      emit*=rim*endcap*mix(.646,1.,smoothstep(.089,.823,abs(dot(v,ori))));
    }else if(typ==32){
      vec2 uv=vec2(p.x+.876*p.y,p.y+p.z);
      float silk=sin(uv.x*138.+1.726*sin(uv.y*188.))*sin(uv.y*124.+2.691*sin(uv.x*165.));
      float fineWeave=(noise2(uv*458.)-.5);
      c*=.968+.054*silk+.113*fineWeave;
      rough=.535+.137*silk;
    }else if(typ==28){
      // Quarter-cut oak veneer, continuous grain on the mitred edge, satin oil.
      vec2 grainAxis=flatTop&&p.x>39.?coord.yx:coord;
      vec2 xy=grainAxis*vec2(.348,1.334)+vec2(.731,-.491)*variety;
      xy.y+=.028*(noise2(xy*vec2(2.9,4.7))-.49);
      vec3 rings=scan(xy,3.)-vec3(.632,.494,.343);
      vec2 pores=scan(xy,13.).xy-.5;
      float swirl=noise2(grainAxis*vec2(6.4,47.61)+variety*8.)-.5;
      float fibre=noise2(grainAxis*vec2(32.83,292.86))-.5;
      c*=vec3(.984,1.099,1.163)+1.513*rings+.212*swirl+.14*fibre;
      rough=clamp(.318+.193*fibre-.46*rings.g+.079*swirl,.19,.452);
      vec3 dn=flatTop?vec3(pores,0.):an.x>an.y?vec3(0.,pores):vec3(pores.x,0.,pores.y);
      N=normalize(N+dn*.736);
    }else if(typ==5){
      vec2 xy=coord*vec2(.367,1.326);
      vec3 grain=scan(xy+variety*.94,7.);
      if(p.z>-.05&&abs(p.x)<98.&&p.y<96.)grain=scan(xy,3.);
      c*=.84+.444*grain;
      if(flatTop&&p.z<19.85&&dist>1.15)c*=1.-.167*strip(coord.y*5.16,.012);
    }else if(typ==17){
      float b=floor((p.x+p.y)*.191+tex.y*.337);
      float hue=hash2(floor((p.xy+vec2(.018))*.37))-.5;
      vec2 grainUV=vec2(tex.x*1.832,tex.y*.079+.15*floor((p.y+p.x)*.511));
      vec3 wood=scan(coord*vec2(.327,1.53),7.);
      float fineGrain=grey(tex*vec2(4.73,.27)+.4,3.);
      c*=vec3(.627,.702,.788)+.914*wood+.187*(fineGrain-.436);
      float rim=min(tex.y,1.-tex.y);
      c*=.71+.29*smoothstep(.005,.042,rim);
      if(dist<28.){
         vec2 dr=vec2((abs(tex.x-.5)-.448)*4.63,(tex.y-.5)*.193);
         float bolt=1.-smoothstep(.006,.013,length(dr));
         c=mix(c,vec3(.16,.158,.151),bolt);
      }
      c*=.971+.037*noise2(p.xy*4.16);
    }else if(typ==6){
      c*=1.+fine*.094*(grey(coord*2.856,2.)-.484);
    }else if(typ==7){
      float asphalt=albedo.r<.34?1.:.0;
      vec2 xy=coord*.243;
      float base=grey(xy,4.);
      c*=.937+.87*(base-.277)+.236*(grey(coord*.0154,1.)-.495);
      N=normalize(N+vec3((scan(xy,12.).xy-.5)*fine*.24,0.));
    }else if(typ==8){
      vec2 uv=p.xy*.203;
      vec3 grass=scan(uv,5.);
      float g=grey(.218*uv.yx,6.)-.484;
      float h=noise2(uv*.21)+noise2(uv*1.33)*.29;
      c=c*vec3(.771,.828,.697)*(.512+grass.g*.724+g*.31+h*.135);
      c*=.855+.175*noise2(.016*p.xy)+.045*sin(.628*p.x+.476*p.y)+.116*noise2(p.xy*1.514);
      c*=1.-.18*fine*(1.-grey(p.xy*2.541,6.));
      vec2 fxy=mat2(.856,.516,-.516,.856)*p.xy;
      float coverageA=.63*noise2(fxy*.069)+.25*noise2(fxy*.232)+.12*noise2(fxy*1.529);
      float dry=smoothstep(.5,.89,coverageA);
      float swath=sin(fxy.x*.542+noise2(p.xy*.064)*1.73);
      c*=vec3(1.069,.976,.896)*(.91+.172*coverageA+.048*swath);
      c=mix(c,vec3(.561,.472,.275)*(.736+.444*grass.g),dry*.482);
      c*=vec3(1.)+fine*.36*(scan(fxy*1.056,5.)-vec3(.331,.382,.208));
      N=normalize(N+vec3((scan(uv,11.).xy-.5)*fine*.65,0.));
    }else if(typ==9){
      c=albedo.r>.425?scan(tex,14.)*vec3(.714,.83,.836):c*(.483+.584*scan(coord*1.25,9.));
      rough=.947;
    }else if(typ==15||typ==16){
      c=scan(tex,typ==15?15.:16.)*(.922+.105*f);
      if(typ==16){
          vec3 wave=scan(vec2(tex.x,1.-tex.y),21.)-.5;
          rough=grey(vec2(tex.x,1.-tex.y),22.);
          N=normalize(N+vec3(-N.y,N.x,.0)*wave.x*.73+vec3(.0,.0,wave.y)*.74);
      }
    }else if(typ==12){
      c*=.789+.481*noise2(coord*4.26);
    }else if(typ==13){
      c*=.925+.156*grey(coord*.144,10.);
    }
    if(typ==0&&rough>.653&&rough<.671)c*=.94+.129*tex.y;
    if(fine>.018&&typ!=8&&typ!=10&&typ!=7&&typ!=4){
       vec2 foot=max(fwidth(tex),vec2(.0001));
       vec2 edge=min(tex,1.-tex)/foot;
       float bevel=1.-smoothstep(.07,.91,min(edge.x,edge.y));
       c*=1.+bevel*min(.15,.00179*dist+.064)*fine;
    }
 #endif
 float nl=max(.0,dot(N,sun)),nv=max(.0001,dot(N,v));
 float sh=sunlight(p,ori);
 vec3 R=reflect(-v,N);
 vec3 H=normalize(v+sun);
 float nh=max(dot(N,H),.0);
 vec3 F=fresnel(c*c,metal,nv);
 vec3 envC=skyColor(R,rough*5.,false);
 vec3 skyLight=vec3(.324,.39,.506)*(.734+.326*N.z)*(.338+.679*sky);
 vec3 lamp=(vec3(.097,.092,.092)+vec3(.478,.401,.327)*lampLight+vec3(.072,.084,.1)*sky)*(.94+.209*N.z);
 float falloff=smoothstep(.06,.65,abs(height));
 vec3 indirect=mix(skyLight,lamp,room);
 indirect*=mix(.828,1.,sh*.746+.254)*ao;
 float footTouch=1.-max(N.z,.0);
 float edgeRoom=1.-smoothstep(.01,1.076,max(.0,height));
 indirect*=1.-(1.-falloff)*.213*footTouch;
 float roofAO=sat(1.-abs(p.z-18.932)*.575);
 indirect*=1.-roofAO*.283*step(.48,footTouch);
 vec3 direct=vec3(1.463,1.294,1.083)*nl*sh;
 float lampPool=0.;
 if(twilight>.5){
   lampPool=texture(street,p.xy/512.+.5).r;
   vec3 artificial=vec3(1.23,.756,.356);
   float facade=clamp(1.-abs(abs(p.y-48.28)-47.6)*.224,0.,1.)*step(abs(p.x),64.);
   float vertical=gauss(p.z-1.,.0051);
   float pools=lampPool*gauss(p.z+3.9,.011)*(.587+.428*max(N.z,0.));
   vec3 exterior=skyLight*vec3(.106,.149,.216)*(.614+sky*.56)+artificial*(pools*.525+.061*facade*vertical);
   vec3 interior=vec3(.144,.109,.091)+vec3(1.12,.754,.401)*(.83*lampLight+.126);
   direct*=.018;
   indirect=mix(exterior,interior,room)*ao;
   if(property.z>1.)emit*=2.376;
   if(typ==3&&albedo.r<.26&&hash2(floor(vec2(p.x+p.y,p.z)*.28))>.719)emit=1.14;
   if(typ==0&&property.y>.85&&albedo.r>.84&&albedo.b<.5)emit=1.76;
 }
 if(p.y>48.94&&p.y<68.74&&abs(p.x)<12.58&&p.z>-.002&&p.z<8.97){
   float skylight=gauss(p.x,.016)*smoothstep(48.94,52.,p.y)*smoothstep(.0,1.02,68.74-p.y);
   vec3 blend=vec3(.75,.739,.682)+.138*N.z;
   float shelf=smoothstep(65.23,67.339,p.y);
   blend+=shelf*vec3(.464,.218,.097);
   indirect=mix(indirect,blend*ao*vec3(1.,.97,.958),skylight);
 }
 // Internal daylight fill through the lower sill, tungsten downlights and track spots.
 if(p.z>-.006 && p.z<4.55 && p.y>4.6 && p.y<46.89){
    if(p.x< -63.04 && p.x> -93.92 && p.y>32.98){
      float axial=an.x>an.y?p.y:p.x;
      float r=fract((axial+.54)*.493)-.5;
      float beam=.42+.81*gauss(r,11.6);
      float pool=beam*gauss(p.z-2.381,.64)*(1.-an.z);
      vec3 accents=vec3(.838,.719,.584)*pool;
      float thermal=.893+.113*cos(axial*.979);
      vec3 fill=mix(vec3(.168,.161,.164),vec3(.272,.262,.244),.5+.5*N.z);
      vec3 show=(fill+accents*thermal+vec3(.068,.061,.044)*(.4+.6*N.z))*ao;
      float edge=min(min(p.y-32.98,46.89-p.y),min(p.x+93.92,-p.x-63.04));
      indirect=mix(indirect,show,smoothstep(.0,.76,edge));
    }else if(p.x< -15. && p.x> -45.6 && p.y<24.13){
      float roomWidth=smoothstep(15.,17.84,-p.x)*smoothstep(-45.68,-44.,p.x);
      float court=gauss(p.y-23.55,.131)*(1.-twilight*.938);
      vec3 lit=vec3(.291,.253,.214)+vec3(.164,.145,.108)*lampLight;
      lit+=vec3(.286,.342,.41)*court*(.53+.49*max(N.y,0.));
      lit+=vec3(.077,.065,.051)*gauss(p.y-21.56,.417);
      lit*=mix(vec3(1.),vec3(.817,.728,.677),twilight);
      if(p.z<.05){
        // Soft contact and reflected daylight under the window pots.
        float pot=min(min(abs(p.x+43.272),abs(p.x+39.644)),min(abs(p.x+35.582),abs(p.x+31.519)));
        pot=min(pot,min(abs(p.x+27.699),min(abs(p.x+23.434),abs(p.x+19.24))));
        float d=length(vec2(pot,p.y-22.919));
        lit*=1.-.39*gauss(d,7.)-.17*gauss(d,1.62);
        lit*=1.-.246*gauss(p.y-19.715,12.);
      }
      indirect=mix(indirect,lit*ao*(.934+.139*N.z),roomWidth*smoothstep(6.,12.,p.y)*smoothstep(.0,.304,24.13-p.y));
    }else if(abs(p.x)<17.35&&p.y<23.81){
      float edge=smoothstep(4.68,10.,p.y)*smoothstep(0.,4.59,23.81-p.y)*smoothstep(0.,1.,17.35-abs(p.x));
      float r=fract((p.x+16.4)*.42683)-.5;
      float beam=gauss(r,7.91)*gauss(p.y-12.,.132);
      vec3 lit=vec3(.542,.492,.428)+vec3(.29,.234,.175)*(beam+.673*lampLight);
      lit+=vec3(.279,.368,.514)*gauss(p.y-7.46,.053)*(1.-twilight*.917);
      lit*=mix(vec3(1.),vec3(.761,.703,.653),twilight);
      indirect=mix(indirect,lit*ao*(.915+.162*N.z),edge);
    }
 }
 // Diffuse skylight in the central reading room, light bounced off the raised terraces,
 // and the wall of the two light courts. The lighting follows the building in world space.
 if(p.z<19.8&&p.z> -5.53&&abs(p.x)<96.&&p.y>3.53&&p.y<93.18){
   float openStacks=smoothstep(15.7,18.86,p.x)*smoothstep(.0,2.7,56.827-p.x)*smoothstep(72.2,76.5,p.y)*smoothstep(.0,.78,93.38-p.y)*smoothstep(-.06,.028,p.z)*(1.-smoothstep(4.2,4.75,p.z));
   indirect+=openStacks*ao*(vec3(.144,.143,.138)*(.78+.41*lampLight)+gauss(p.y-93.,.119)*vec3(.683,.773,.862)*(.85-.143*N.y)*(1.-twilight*.947));
   float study=smoothstep(.0,.449,p.x-17.185)*smoothstep(3.506,4.775,p.y)*smoothstep(.0,.244,26.666-p.x)*smoothstep(.0,.185,10.859-p.y)*step(-.01,p.z)*(1.-step(3.23,p.z));
   indirect+=study*ao*vec3(.058,.104,.14)*(.82+.463*lampLight);
   float fill=smoothstep(.08,.95,room)*(.895+.105*N.z);
   float rare=smoothstep(16.81,18.24,-p.x)*smoothstep(-51.9,-50.1,p.x)*smoothstep(12.9,14.3,p.y)*smoothstep(.0,.94,24.3-p.y)*smoothstep(14.62,14.876,p.z);
   float fifth=smoothstep(.0,2.57,12.67-abs(p.x))*smoothstep(28.,30.,p.y)*smoothstep(.0,2.,70.-p.y)*smoothstep(14.62,14.876,p.z);
   float court=smoothstep(11.36,13.,abs(p.x))*smoothstep(.0,2.,45.61-abs(p.x))*smoothstep(22.7,24.17,p.y)*smoothstep(.0,2.1,74.016-p.y);
   float wing=smoothstep(62.,65.,-p.x)*smoothstep(32.,34.,p.y)*smoothstep(.0,2.,47.-p.y)*(1.-step(4.5,p.z))*step(.0,p.z);
   float windowMixA=max(gauss(p.y-23.52,.129),gauss(p.y-72.62,.124));
   float sunspill=windowMixA*max(.0,.641+N.y*.49)*(1.-twilight*.83);
   float daylight=gauss(p.z-17.4,.038)*gauss(p.x, .064);
   indirect+=ao*(
       fill*(1.-wing)*(vec3(.092,.088,.079)*(.918+lampLight*.427)+vec3(.26,.266,.283)*sunspill)
       +fifth*vec3(.352,.37,.415)*(.754+daylight*.253)*(1.-twilight*.537)
       +rare*(vec3(.265,.244,.22)*(.633+.315*lampLight)+sunspill*vec3(.396,.49,.594))
       +court*vec3(.28,.303,.331)*(.628+sky*.52)*(1.-twilight*.918)
    );
    if(rare>.02&&typ==5)c*=mix(vec3(1.),vec3(1.06,1.083,1.097),rare);
 }
 if(p.x>17.26&&p.x<44.412&&p.y>13.39&&p.y<23.88&&p.z>14.83&&p.z<18.644){
    float wash=gauss(p.y-13.491,1.643)*gauss(p.z-16.788,.417);
    float cone=gauss(fract((p.x-22.387)/3.333+.5)-.5,17.);
    if(p.x>21.03&&p.x<35.831&&p.y<20.176){
       float gap=abs(p.y-16.789);
       float beam=gauss(gap-3.151,1.743)*gauss(p.z-17.041,1.342);
       float run=gauss(fract((p.x-21.916)*1.061+.5)-.5,23.);
       float tail=gauss(p.x-35.754,.724)*gauss(p.z-17.074,.771);
       float hot=gauss(p.y-16.79,1.221)*gauss(p.z-15.921,4.333);
       float overhead=gauss(p.z-18.226,5.17);
       wash=0.;
       indirect=ao*(vec3(.511,.443,.409)*(.521+.371*lampLight)+vec3(1.918,1.416,.869)*beam*(.084+.831*run)
               +vec3(.847,.601,.495)*tail+hot*vec3(.317,.311,.288)+overhead*vec3(.232,.197,.174));
    }
    float desk=gauss(p.x-40.33,.244)*gauss(p.y-18.51,.139);
    indirect+=ao*(vec3(.147,.111,.087)*(.88+.26*lampLight)+vec3(.98,.881,.712)*wash*(.443+.557*cone)+
           vec3(.518,.474,.326)*desk+vec3(.242,.291,.34)*gauss(p.y-22.744,.314)*(1.-.93*twilight));
 }
 if(p.x>64.644&&p.x<71.842&&p.y>39.478&&p.y<56.401&&p.z> -.015&&p.z<3.435){
    float up=max(.0,N.z);
    float band=gauss(p.x-68.204,.117);
    float side=gauss(p.x-64.757,1.153)*gauss(p.y-53.659,.359);
    float rinse=gauss(p.y-56.21,.46);
    vec3 faceLight=vec3(.303,.291,.276)*(.42+.58*band)*(.761+.41*up);
    indirect+=ao*(faceLight+vec3(.673,.376,.176)*side+vec3(.324,.099,.082)*rinse);
    if(typ==5 && up>.9 && p.z<.839 && p.z>.623){
       vec3 ray=reflect(-v,N);
       float nextY=clamp(floor((p.y+ray.y*(3.22-p.z)/max(.065,ray.z)-40.793)/2.039+.5),0.,7.)*2.039+40.793;
       vec3 l=normalize(vec3(68.204,nextY,3.22)-p);
       indirect+=vec3(1.087,.977,.848)*pow(max(0.,dot(ray,l)),55.);
    }
 }
 if(p.x< -65.08&&p.x> -76.377&&p.y>56.679&&p.y<63.282&&p.z>4.902&&p.z<8.345){
    indirect+=vec3(.222,.239,.269)*(.841+.446*lampLight)*ao;
    indirect+=vec3(.245,.244,.283)*gauss(p.y-60.65,2.118)*gauss(p.z-6.321,1.912);
 }
 if(p.x< -87.62&&p.x> -94.942&&p.y>49.762&&p.y<60.363&&p.z>4.903&&p.z<9.421){
    float side=gauss(abs(p.x+91.274)-3.067,2.36);
    float pool=gauss(fract((p.y-50.291)/2.562)-.5,13.)*side;
    float projector=gauss(p.x+91.274,.119)*gauss(p.y-58.814,.247);
    indirect=vec3(.071,.069,.096)*(.812+lampLight*.736)*(.851+.231*N.z);
    indirect+=vec3(.763,.894,1.27)*projector+vec3(.97,.66,.319)*pool;
    indirect*=ao;
 }
 if(auditorium){
    float across=abs(p.y-48.28);
    float roomSide=smoothstep(9.,11.68,across);
    float up=clamp(N.z,.0,1.);
    float flood=gauss(p.x-69.862,.138)*(.481+.519*gauss(across-4.93,.179));
    float art=gauss(p.z-8.223,.274)*gauss(p.x-66.279,.092);
    float wallwash=gauss(p.z-11.081,.349)*max(roomSide,.484*gauss(p.x-66.,.19));
    float sconce=gauss(p.z-8.539,1.562)*roomSide*gauss(fract((p.x-73.266)/4.125+.5)-.5,11.);
    vec3 ambient=vec3(.209,.201,.184)*(.719+.513*lampLight)*(.926+.45*up);
    vec3 bounce=vec3(.147,.182,.236)*art+vec3(.273,.198,.148)*gauss(p.x-70.53,.113);
    vec3 lightA=ambient+vec3(1.364,1.058,.771)*flood*(.362+.636*up)+bounce;
    lightA+=vec3(.784,.633,.458)*wallwash*(.65+.34*cos(1.79*p.x))+
            vec3(1.123,.921,.613)*sconce;
    float rise=gauss(across-5.38,.114)*(.392+.536*lampLight);
    lightA+=vec3(.113,.113,.123)*rise*max(.07,.611+N.x*-.343);
    if(p.x>73.51&&p.z<8.06)lightA*=.785+.229*gauss(fract((p.x-74.291)/3.306)-.5,6.);
    indirect=lightA*(.282+.718*ao)*(1.-.36*twilight);
    if(typ==22)indirect+=vec3(.111,.061,.058)*(1.-twilight*.32);
    if(typ==5&&p.z>5.45&&p.z<5.71&&up>.92&&p.x<71.68){
       vec3 lightDir=normalize(vec3(71.8,48.28,13.72)-p);
       float mirror=pow(max(.0,dot(reflect(-v,N),lightDir)),12.);
       indirect+=vec3(1.264,1.181,.916)*(mirror*.89+.17);
       c*=.964+.112*grey(p.xy*vec2(.19,2.073),7.);
    }
 }
 if(lightUV.x>.0001){
    vec3 transfer=texture(transport,lightUV).rgb;
    vec3 irradiance=12.*transfer*transfer*transfer;
    if(typ==31&&p.y>16.59&&p.y<16.976&&p.z>16.066&&p.z<16.124)
       irradiance*=vec3(.695,.665,.721);
    indirect=irradiance*vec3(.941,1.,1.087);
    direct*=.026;
 }
 vec3 col=pow(max(c,vec3(0)),vec3(2.2));
 #if defined(CUT) && !defined(LABEL) && !defined(ART)
      float trans=max(-dot(N,sun),0.);
      float lit=sh*(.11+.72*nl+trans*.26);
      col*=vec3(.344,.386,.383)*(.56+.51*sky)+vec3(1.417,1.342,1.069)*lit;
      #ifdef POTHOS
        float reflected=pow(max(0.,dot(normalize(vec3(.187,.392,1.)),R)),54.);
        float sheen=pow(1.-min(1.,nv),2.8);
        float translucent=.21+.16*max(.0,-N.z);
        col+=vec3(.176,.147,.026)*translucent*max(.0,N.x*.82+N.y*.41+.43);
        col+=vec3(.107,.121,.104)*reflected+.023*sheen;
        col*=.641+.387*smoothstep(.283,1.48,height);
      #endif
      if(twilight>.5)col*=vec3(.144,.182,.249)+vec3(.291,.209,.114)*lampPool+.431*room;
      col+=vec3(.014,.018,.01)*gauss(1.-dot(-v,sun),3.)*sat(sh);
 #elif defined(GLASS)
      float ff=pow(1.-nv,3.84);
      float tint=(albedo.r>.882?.088:albedo.g<.71?.511:.239)*(1.-.61*twilight);
      float refl=.301+.667*ff;
      if(R.z<0.)envC=mix(envC,vec3(.14,.173,.167),.38);
      envC*=mix(.19,1.,1.-room);
      vec3 glassC=col*mix(vec3(.183,.224,.251),vec3(.247,.321,.344),sh);
      float sceneWeight=0.;
      if(windowMix>.5&&abs(dot(ori,windowPlane.xyz))>.998&&abs(dot(vec4(p,1.),windowPlane))<.085){
        vec4 projected=windowClip*vec4(p,1.);
        vec2 uv=projected.xy/projected.w*.5+.5+(N-ori).xy*.103;
        float edge=min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y));
        sceneWeight=smoothstep(.002,.048,edge)*step(.0,projected.w);
        vec3 surface=texture(windowMap,clamp(uv,.0,1.)).rgb;
        vec3 raw=toScene(surface);
        envC=mix(envC,min(raw,vec3(2.85)),sceneWeight*.944);
      }
      col=mix(glassC,envC*(.792+.173*sh),refl+.132*sceneWeight);
      col+=vec3(.773,.739,.561)*pow(nh,730.)*sh*(1.-twilight);
      alpha=clamp(tint+ff*.481+refl*.165+sceneWeight*.093*(1.-.92*twilight),.103,.947);
      if(exhibit){
          alpha=.049+.569*pow(1.-nv,4.881);
          bool plus=ori.y>0.;
          bool endPane=abs(ori.x)>.995&&abs(p.x-caseEndX)<.012;
          float activeBank=endPane?caseVisible.z:(plus?caseVisible.y:caseVisible.x);
          if((endPane||(abs(ori.y)>.542&&ori.z>.808))&&abs(p.y-16.777)<.752&&p.z<16.14){
             mat4 projection=endPane?caseEnd:(plus?casePos:caseNeg);
             vec4 clipP=projection*vec4(p,1.);
             vec2 tc=clipP.xy/max(.00001,clipP.w)*.5+.5;
             vec2 err=(N-ori).xy*.21;
             float border=min(min(tc.x,tc.y),min(1.-tc.x,1.-tc.y));
             float useRef=activeBank*step(.0,clipP.w)*smoothstep(.0,.009,border);
             tc=clamp(tc+err,.001,.999);
             float tile=endPane?2.:(plus?1.:0.);
             tc.x=(tc.x+tile)/3.;
             vec3 tintC=texture(caseMap,tc).rgb;
             // The weak second reflection is a displaced virtual image, not a blur.
             // The reflected ray traverses the 8 mm section twice. At grazing angles
             // reflection from the outer interface dominates.
             vec3 rayT=refract(-v,ori,1./1.517);
             float ct=max(.55,-dot(rayT,ori));
             vec3 rear=p+(rayT+ori*ct)*(.016/ct)*(dist/(dist+2.392));
             vec4 clipR=projection*vec4(rear,1.);
             vec2 tcR=clamp(clipR.xy/max(.00001,clipR.w)*.5+.5+err,.001,.999);
             tcR.x=(tcR.x+tile)/3.;
             vec3 twin=texture(caseMap,tcR).rgb;
             vec3 reflectedFlux=mix(toScene(tintC),toScene(twin),.413*smoothstep(.05,.41,nv));
             float fade=.82+.17*grey(p.xy*.75,10.);
             col=mix(envC,min(vec3(3.52),reflectedFlux*vec3(.893,.921,.927)),useRef);
             alpha=clamp((.117+.797*pow(1.-nv,4.38))*fade+.338*pow(tintC.r,10.)*useRef,.072,.91);
          }
      }
      if(paneForward>.5){
         // Snell's law at the first interface. On the second, the direction
         // is parallel again. Project the offset, not a normal-dependent blur.
         vec3 dirIn=refract(-v,ori,1./1.517);
         float cosT=max(.55,-dot(dirIn,ori));
         vec3 exitP=p+dirIn*(.008/cosT);
         vec4 clip0=paneVP*vec4(p,1.);
         vec4 clip1=paneVP*vec4(exitP,1.);
         vec2 a0=clip0.xy/max(.001,clip0.w);
         vec2 a1=clip1.xy/max(.001,clip1.w);
         vec2 backUV=.5+.5*mix(a0,a1,dist/(dist+.114));
         vec3 seen=toScene(texture(paneBackground,clamp(backUV,.0001,.9999)).rgb);
         float front=pow(abs((nv-1.517*cosT)/max(.01,nv+1.517*cosT)),2.);
         float back=pow(abs((1.517*nv-cosT)/max(.01,1.517*nv+cosT)),2.);
         float fres=(front+back)/(1.+.5*(front+back));
         bool smoothPane=abs(ori.z-.82926)<.007&&abs(abs(ori.y)-.559)<.031;
         float edge=1.-max(abs(ori.x),float(smoothPane));
         vec3 tint=mix(vec3(.973,.994,.986),vec3(.484,.722,.623),edge);
         // A polished arris reflects the nearby dark metal rebate.
         vec3 reflected=mix(col,vec3(.091,.133,.115)+envC*.15,edge*.846);
         float weight=clamp(fres+.165*smoothstep(1.57,3.52,col.r)+.206*edge,.078,.94);
         col=mix(seen*tint,reflected,weight);
         alpha=1.;
      }
 #elif defined(WATER)
      float fr=.147+.775*pow(1.-nv,3.961);
      vec4 projected=mirrorClip*vec4(p,1.);
      vec2 mu=projected.xy/projected.w*.5+.5+N.xy*.112;
      vec3 refl=envC;
      if(reflecting>.5&&projected.w>0.0&&all(greaterThan(mu,vec2(0.)))&&all(lessThan(mu,vec2(1.)))){
        vec3 src=texture(planar,mu).rgb;
        refl=pow(src,vec3(2.5))*.817;
      }
      vec3 bottom=col*vec3(1.061,1.052,.962)*(.548+sh*.972);
      bottom*=.721+.431*noise2(p.xy*.113);
      col=mix(bottom,refl*(.612+.079*sh),fr);
      col+=vec3(.021,.046,.028)*sh*(1.-twilight);
      col+=pow(nh,1442.)*sh*vec3(2.095,1.749,1.245)*(1.-twilight);
      if(twilight>.5)col*=mix(vec3(.167,.202,.283),vec3(.774,.783,.892),fr);
 #else
      float expn=2./max(.0014,rough*rough*rough*rough)-2.;
      float highlight=(expn+4.)*.047*pow(nh,max(1.,expn));
      vec3 spec=F*highlight*sh*vec3(1.48,1.34,1.)*(1.-.94*twilight);
      vec3 diff=col*(direct+indirect)*(1.-metal*.85);
      vec3 reflection=envC*F*(.756-.719*rough)*(1.-.947*room)*(.36+.64*sky);
      if(typ==5&&reflecting>.5&&abs(mirrorZ-.666)<.01&&p.z>.634&&p.z<.818&&N.z>.95){
         vec4 clip=mirrorClip*vec4(p,1.);
         vec2 uv=clip.xy/clip.w*.5+.5;
         float slope=grey(p.xy*vec2(.69,2.834),5.);
         uv.y+=(slope-.5)*.051;
         vec3 f0=texture(planar,uv).rgb;
         vec3 f1=texture(planar,uv+vec2(.0014,.018)).rgb;
         vec3 f2=texture(planar,uv-vec2(.0014,.018)).rgb;
         vec3 bounce=.41*f0+.295*(f1+f2);
         reflection+=pow(bounce,vec3(2.48))*(.092+.446*pow(1.-nv,3.));
      }
      if(typ==24&&windowMix>.5&&abs(ori.y)>.975&&abs(dot(vec4(p,1.),windowPlane))<.115){
         vec4 clip=windowClip*vec4(p,1.);
         vec2 uv=clip.xy/clip.w*.5+.5;
         float edge=min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y));
         vec3 image=texture(windowMap,clamp(uv,.0,1.)).rgb;
         float varnish=.074+.643*pow(1.-nv,3.);
         reflection+=pow(image,vec3(2.47))*varnish*smoothstep(.003,.053,edge);
      }
      if(room>.4 && flatTop && N.z>.76 && abs(p.z-mirrorZ)<.046 && reflecting>.5){
         vec4 clip=mirrorClip*vec4(p,1.);
         vec2 xy=clip.xy/clip.w*.5+.5;
         float offset=.0014+rough*.002;
         vec3 mirrorCol=(texture(planar,xy).rgb*2.+texture(planar,xy+vec2(offset,0)).rgb+
                         texture(planar,xy+vec2(-offset,offset)).rgb+texture(planar,xy+vec2(-offset)).rgb)*.2;
         float shine=(1.-smoothstep(.25,.79,rough))*(.096+pow(1.-nv,3.)*.498);
         if(typ==19||typ==20||typ==5||typ==27){
           float polished=typ==27?.068:typ==20?.163:typ==19&&albedo.b>albedo.r?.044:.072;
           vec2 radius=vec2(.0052,.0123)*(typ==27?mix(.91,2.1,smoothstep(.18,.36,rough)):typ==20?1.3:.93);
           vec3 blur=vec3(0.);
           for(int k=0;k<8;k++){
              float phase=float(k)*2.39996+6.28*hash2(gl_FragCoord.xy);
              blur+=textureLod(planar,xy+vec2(cos(phase),sin(phase))*radius*sqrt((float(k)+.5)*.125),0.).rgb*.125;
           }
           shine=polished+pow(1.-nv,3.2)*(typ==27?.256:.301);
           diff=mix(diff,pow(mix(mirrorCol,blur,.741),vec3(2.35))*(typ==20?.702:.93),shine);
           diff+=vec3(.126,.116,.097)*pow(max(.0,mirrorCol.r),6.)*(typ==27?.663:1.);
         }else diff=mix(diff,pow(mirrorCol,vec3(2.76))*.669,shine);
      }
      if(twilight>.5&&flatTop&&N.z>.78&&room<.55&&(typ==1||typ==10||typ==4||typ==7||typ==17)){
        float undulate=grey(p.xy*.161,2.);
        float wetness=.18+.82*smoothstep(.24,.61,.64*undulate+.36*noise2(p.xy*.563));
        float fr=.19+.714*pow(1.-nv,2.59);
        if(reflecting>.5&&abs(p.z-mirrorZ)<.33){
          vec4 clip=mirrorClip*vec4(p,1.);
          vec2 uv=clip.xy/clip.w*.5+.5;
          vec2 n=(scan(p.xy*vec2(.127,.42),12.).rg-.5)*.021;
          vec2 off=vec2(.00173,.00514)*(1.5-wetness);
          uv+=n;
          vec3 reflected=(texture(planar,uv).rgb*2.+texture(planar,uv+off).rgb+
                          texture(planar,uv-off).rgb+texture(planar,uv-vec2(0.,off.y)).rgb)*.2;
          reflection+=pow(reflected,vec3(2.58))*fr*wetness*.81;
        }
        diff*=.816;
      }
      if(typ==9)reflection*=.171;
      if(room<.88&&p.z< -3.54&&p.z> -5.93&&abs(p.x)<179.6&&abs(p.y-8.)<179.6){
          // Exterior foot, canopy and plinth contact use the same world origin as the scans.
          vec2 uv=(p.xy+vec2(180.,172.))/360.;
          float south=step(.5,uv.y);
          uv.y=uv.y*2.-south;
          float contact=texture(contactMap,vec3(uv,5.+south)).r;
          float baseContact=(1.-smoothstep(.069,1.829,p.z+5.561))*
               (1.-smoothstep(168.,179.,max(abs(p.x),abs(p.y-8.))));
          float absorption=contact*baseContact*(1.-.61*sh*nl)*(1.-room)*(.46+.54*max(N.z,.0));
          diff*=1.-vec3(.867,.879,.898)*absorption;
          reflection*=1.-.67*absorption;
      }
      if(p.x>38.61&&p.x<44.22&&p.y>13.53&&p.y<22.68&&p.z>14.95&&p.z<18.48){
          vec3 toLight=normalize(vec3(39.325,18.759,17.934)-p);
          float lampCos=max(.0,dot(N,toLight));
          float shell=.24+.415*lampCos+.156*max(N.z,.0)+.187*max(-N.x,.0);
          if(lightUV.x<.0001&&emit<.1){
             float envelope=(1.-smoothstep(43.18,43.75,p.x));
             diff*=mix(.844,.608,1.-envelope)*(.359+.951*shell);
             diff*=vec3(1.,.984,.96);
          }
          if(studyReady>.5){
             float lampVisibility=studyShadow(p,ori);
             float opacity=lightUV.x>.0001?.244:.439;
             diff*=1.-opacity*(1.-lampVisibility);
             if(p.z>15.748&&p.z<15.881&&p.x>39.98&&p.x<40.867){
                float lut=grey(p.xy*3.533,10.)-.32;
                float top=pow(max(.0,N.z),5.);
                if(albedo.r>.473&&albedo.g<.29&&typ!=18){
                   c*=vec3(.842,.814,.76);
                   diff*=vec3(.621,.622,.613)*(.72+.49*lampCos+.277*lut);
                   diff+=vec3(.038,.021,.014)*pow(1.-nv,2.33);
                }
                if(typ==29)diff*=1.+.133*lut+.048*top;
             }
             if(typ==30||rough<.43||metal>.176){
                vec3 specRoom=toScene(localReflection(p,R,rough*9.7-.42));
                vec3 power=min(vec3(1.61),specRoom)*F;
                float edge=pow(1.-nv,3.);
                if(typ==30){
                   diff*=.74+.214*lampCos;
                   diff+=col*vec3(.015,.017,.02);
                   power*=vec3(1.61,1.727,1.751);
                }
                reflection=mix(reflection,power*(1.-.764*rough),1.-smoothstep(.366,.533,rough));
                float nh0=max(.0,dot(reflect(-v,N),toLight));
                spec+=vec3(.359,.261,.138)*pow(nh0,2./max(.0047,rough*rough))*(.43+edge)*lampVisibility;
             }
          }
          // Finite-area reflections of the real studio ceiling, highlight strips and side windows.
          float t=(18.57-p.z)/max(.01,R.z);
          vec2 L=p.xy+t*R.xy;
          float spread=.115+(typ==30?.029:.213)*t;
          float panel=0.;
          for(int j=0;j<3;++j){
            float cx=j==0?39.513:j==1?41.832:43.026;
            for(int k=0;k<3;++k){
               float cy=k==0?15.076:k==1?18.041:20.789;
               vec2 distance=(L-vec2(cx,cy))/spread;
               panel+=exp(-dot(distance,distance));
            }
          }
          float day=max(.0,R.y)*gauss(R.z-.154,28.322)*(1.-twilight*.977);
          float ceiling=smoothstep(.04,.434,R.z);
          vec3 roomEnv=vec3(1.,.775,.539)*ceiling*(.069+panel)+vec3(.62,.787,1.024)*day;
          if(typ==30){
             spec+=roomEnv*(.478+pow(1.-nv,3.)*.417)+vec3(.029,.035,.044)*pow(1.-nv,2.26);
             diff+=col*vec3(.021,.012,.007);
          }else if(typ==28||metal>.41){
             spec+=roomEnv*(.065+.297*pow(1.-nv,3.2))*max(0.,1.23-rough*1.462);
          }
       }
      if((typ==28||typ==31)&&p.x>21.1&&p.x<35.4){
         // Evaluate the large reflected emitters in the wood's varnish lobe.
         float k=(18.17-p.z)/max(.001,R.z);
         vec2 lum=p.xy+R.xy*k;
         float spread=.16+rough*k*.53;
         vec2 rail=vec2((fract((lum.x-22.246)/1.359+.5)-.5)*1.359,abs(lum.y-16.792)-2.731);
         float r2=dot(rail,rail)/(spread*spread);
         float glow=exp(-r2*1.66)*(.177+.43*pow(1.-nv,3.));
         float wrap=.037*max(0.,R.z)*smoothstep(14.,16.,p.z);
         spec+=vec3(1.,.812,.636)*(glow+wrap)*smoothstep(.13,.4,R.z)*(.86+.17*variety);
         // Broad return of the foyer on oil-finished oak at the lower cabinet doors.
         if(typ==31&&p.z<16.18&&abs(p.y-16.777)<.785){
            float door=gauss(R.y,.99)*gauss(R.z-.073,2.21)*max(.0,-R.x);
            float w=.019+.161*pow(1.-nv,2.6);
            spec+=vec3(.619,.798,.996)*door*w*(1.-.84*twilight);
         }
      }
      if(room>.021 && height>-.04 && height<.76 && abs(p.x)<99.){
         vec2 lookup=(p.xy+N.xy*.097-vec2(.0,48.28))/vec2(200.,100.)+.5;
         float index=floorZ<-.672?0.:floorZ<.8?1.:floorZ<6.?2.:floorZ<12.?3.:4.;
         float footprint=texture(contactMap,vec3(lookup,index)).r;
         float grounded=(1.-smoothstep(.053,.759,height))*(flatTop?.986:.393);
         float ambient=room*grounded*footprint*(1.-.55*sh*nl);
         diff*=vec3(1.)-ambient*vec3(.937,.949,.965);
         reflection*=1.-.288*ambient;
      }
      col=diff+reflection+spec+col*emit;
 #endif
 float haze=1.-exp(-.00021*max(0.,dist-33.)-.00000263*pow(max(.0,dist-254.),2.));
 col=mix(col,mix(vec3(.846,.996,1.102),vec3(.083,.127,.199),twilight),haze);
 gl_FragColor=vec4(film(col),alpha);
}`
export function materials(a,common){
 const mats={},depth={},cache={}
 const globals={...common,transport:{value:a.transport},field:{value:a.probe},contactMap:{value:a.floors},env:{value:a.sky},pal:{value:a.pal},maps:{value:a.atlas}}
 for(let k of ['solid','glass','water',...Object.keys(a.cuts)]){
    let cut=k in a.cuts
    const defines={}
    if(cut)defines.CUT=1
    if(k==='signs')defines.LABEL=1
    if(['fresco','scroll','memory','inkpaper','album','figures','leaves','stationery','porcelain','projected'].includes(k))defines.ART=1
    if(k==='projected')defines.PROJECTED=1
    if(k==='porcelain')defines.PORCELAIN=1
    if(k==='leaf0')defines.TREE=1
    if(k==='leaf5')defines.POTHOS=1
    if(k==='glass')defines.GLASS=1
    if(k==='water')defines.WATER=1
    let uniforms={...globals,image:{value:a.cuts[k]||null}}
    mats[k]=new T.ShaderMaterial({uniforms,defines,vertexShader:vert,fragmentShader:frag,
           transparent:k==='glass',depthWrite:k!=='glass',side:k==='glass'?T.FrontSide:T.DoubleSide,forceSinglePass:true})
    mats[k].defaultAttributeValues={...mats[k].defaultAttributeValues,bounced:[0,0],placement:[0,0,0]}
    if(cut)depth[k]=new T.ShaderMaterial({uniforms,defines,vertexShader:shadowVert,fragmentShader:shadowFrag,side:T.DoubleSide})
    else depth[k]=cache.s??=new T.ShaderMaterial({uniforms,vertexShader:shadowVert,fragmentShader:shadowFrag,side:T.DoubleSide})
 }
 return {mats,depth}
}
export function dome(a,common){
 const mat=new T.ShaderMaterial({
   vertexShader:'varying vec3 d; void main(){d=position; vec4 p=projectionMatrix*viewMatrix*vec4(position+cameraPosition,1.);gl_Position=p.xyww;}',
   fragmentShader:skybox+'varying vec3 d;void main(){gl_FragColor=vec4(film(skyColor(normalize(d),0.,true)),1.);}',
   uniforms:{...common,env:{value:a.sky}},depthWrite:false,depthTest:true,side:T.BackSide
 })
 const obj=new T.Mesh(new T.SphereGeometry(1200,30,16),mat)
 obj.frustumCulled=false;obj.renderOrder=9
 return obj
}
