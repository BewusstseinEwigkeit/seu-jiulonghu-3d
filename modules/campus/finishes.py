"""Fine-scale, physically sized finishes. The same network is shared by instances."""

def glazing(m,key):
    """Two real interfaces, separate microfacet lobes. A finite pane offsets rays
    laterally. Its specular spread must never be applied to the transmitted image."""
    cabinet=key=='museumglass'
    m.shade('展柜玻璃 · 八毫米超白' if cabinet else '画框玻璃 · 防眩薄板',key,(.964,.987,.984),.009)
    pos=m.node('TexCoord').outputs['Object']
    geom=m.node('NewGeometry')
    N=geom.outputs['True Normal']
    flaws=m.image('stain',m.vec('SCALE',pos,.974))
    patch=m.noise(m.vec('MULTIPLY',pos,(.663,.12,.317)),29.,3)
    metal=m.node('BsdfAnisotropic')
    m.feed(metal.inputs[0],(.993,.998,.996,1.))
    rough=m.val('ADD',m.remap(flaws,.061,.793,.017,.003),m.remap(patch,.22,.76,.001,.0047))
    m.feed(metal.inputs['Roughness'],rough)
    waves=m.node('Bump')
    m.feed(waves.inputs['Height'],m.noise(pos,1.86,1))
    m.feed(waves.inputs['Distance'],.000216);m.feed(waves.inputs['Strength'],.165)
    m.feed(waves.inputs['Normal'],N)
    m.feed(metal.inputs['Normal'],waves.outputs['Normal'])
    if cabinet:
        through=m.node('BsdfRefraction')
        m.feed(through.inputs['Color'],(.989,.997,.995,1.))
        m.feed(through.inputs['Roughness'],.0001)
        m.feed(through.inputs['IOR'],1.517)
        m.feed(through.inputs['Normal'],N)
        fr=m.node('Fresnel');m.feed(fr.inputs['IOR'],1.517);m.feed(fr.inputs['Normal'],N)
        share=fr.outputs[0]
    else:
        through=m.node('BsdfTransparent');m.feed(through.inputs[0],(.991,.995,.992,1.))
        dot=m.node('VectorMath',operation='DOT_PRODUCT')
        m.feed(dot.inputs[0],geom.outputs['Incoming']);m.feed(dot.inputs[1],N)
        rf=m.val('POWER',m.val('SUBTRACT',1.,m.val('ABSOLUTE',dot.outputs['Value']),clip=True),5.)
        share=m.val('MULTIPLY_ADD',rf,.628,.024)
    surface=m.node('MixShader')
    m.feed(surface.inputs[0],share);m.feed(surface.inputs[1],through.outputs[0]);m.feed(surface.inputs[2],metal.outputs[0])
    # Explicit direct-light visibility prevents a false opaque shadow from a closed sheet.
    sky=m.node('BsdfTransparent');m.feed(sky.inputs[0],(.951,.964,.962,1.))
    ray=m.node('LightPath');mix=m.node('MixShader')
    m.feed(mix.inputs[0],m.val('MAXIMUM',ray.outputs['Is Shadow Ray'],ray.outputs['Is Diffuse Ray']))
    m.feed(mix.inputs[1],surface.outputs[0]);m.feed(mix.inputs[2],sky.outputs[0])
    m.feed(m.out.inputs[0],mix.outputs[0]);m.layout()

def xuan(m,sh,color,pos):
    # The sized paper is slightly lower and glossier where the ink has settled.
    fibre=m.noise(m.vec('MULTIPLY',pos,(1.01,.61,2.543)),427.,2)
    ridges=m.noise(m.vec('MULTIPLY',pos,(.36,.751,1.639)),58.,3)
    ink=m.remap(color,.024,.678,1.,0.)
    inked=m.node('Gamma')
    m.feed(inked.inputs[0],color);m.feed(inked.inputs[1],1.246)
    m.feed(sh.inputs[0],m.vec('SCALE',inked.outputs[0],m.val('MULTIPLY',m.remap(fibre,.172,.773,.859,1.131),m.remap(ridges,.214,.837,.94,1.039))))
    m.feed(sh.inputs['Roughness'],m.remap(ink,.0,1.,.737,.424))
    m.feed(sh.inputs['Sheen Weight'],.061)
    low=m.val('MULTIPLY_ADD',ink,-.387,m.val('MULTIPLY',ridges,.716))
    m.bump(m.val('ADD',low,fibre),.000217,.357)

def tactile(m,sh,key,c,cat,pos):
    # All lengths in metres. Mineral speckle and wood follow their own unit systems.
    def mul(a,b):return m.val('MULTIPLY',a,b)
    def add(a,b):return m.val('ADD',a,b)
    def scaled(v,a):return m.vec('SCALE',v,a)
    def scan(name,s):return m.image(name,scaled(pos,s))
    def shade(src,k):return m.feed(sh.inputs[0],scaled(src,k))
    def rough(f):m.feed(sh.inputs['Roughness'],f)
    def merge(tex,k):return m.mix((*c,1.),tex,k)
    def grid(period):
        axis=m.node('SeparateXYZ');m.feed(axis.inputs[0],pos)
        return [m.val('FRACT',mul(axis.outputs[j],1/period)) for j in range(2)]
    def cracks(size,fraction):
        u,v=grid(size)
        return m.val('LESS_THAN',m.val('MINIMUM',u,v),fraction)
    if cat==25:
        fine=m.noise(pos,89.5,2)
        joint=cracks(.603,.004)
        u,v=grid(.0162)
        x=add(u,-.5);y=add(v,-.5)
        sep=add(mul(x,x),mul(y,y))
        holes=m.remap(sep,.011,.026,.793,0)
        dark=m.val('MAXIMUM',holes,mul(joint,.449))
        shade(merge(scan('stain',.22),.097),mul(m.remap(fine,.16,.81,.926,1.038),add(1.,mul(-1.,dark))))
        m.bump(dark,-.00283,.687)
    if cat==26:
        plaster=m.noise(pos,432.,3)
        grain=scan('stain',.472)
        wash=m.noise(pos,.603,4)
        shade(merge(grain,.119),mul(m.remap(wash,.187,.85,.839,1.069),m.remap(plaster,.22,.73,.938,1.041)))
        rough(m.remap(grain,.09,.745,.768,.563))
        m.bump(plaster,.00051,.539)
    if cat==27:
        # 800 mm satin stone. Grout, bevel, slip and cloudy polish have distinct responses.
        axis=m.node('SeparateXYZ');m.feed(axis.inputs[0],pos)
        def gridline(i):
            x=mul(add(axis.outputs[i],(.35,.22)[i]),1.25)
            a=m.val('FRACT',add(x,.5))
            return m.val('ABSOLUTE',add(a,-.5))
        sep=m.val('MINIMUM',gridline(0),gridline(1))
        rim=m.remap(sep,.00157,.0041,1.,0.)
        join=m.remap(sep,.00112,.00196,1.,0.)
        # No phantom second grid from the scan's photographic grout.
        cells=m.vec('FLOOR',scaled(m.vec('ADD',pos,(.35,.22,0.)),1.25),(0.,0.,0.))
        wn=m.node("TexWhiteNoise",noise_dimensions='3D');m.feed(wn.inputs['Vector'],cells)
        scatter=wn.outputs['Value']
        at=m.vec('ADD',pos,scaled(wn.outputs['Color'],.518))
        tile=scan('hall',.572)
        speck=m.noise(at,306.,3)
        dirt=scan('patina',.414)
        grain=m.image('floorfine',scaled(at,.529))
        softness=mul(m.remap(dirt,.139,.566,.358,.178),m.remap(scatter,0,1,.805,1.068))
        rough(add(softness,mul(join,.346)))
        pat=m.remap(tile,.064,.672,.822,1.151)
        basec=mul(mul(pat,m.remap(speck,.141,.827,.723,1.226)),m.remap(dirt,.126,.679,.9,1.068))
        basec=mul(basec,m.remap(scatter,0,1,.926,1.074))
        shade(merge(tile,.219),mul(basec,add(1.,add(mul(join,-.616),mul(rim,-.084)))))
        bump=add(mul(-.8,rim),mul(join,-.39))
        m.bump(add(bump,add(mul(.059,speck),mul(.241,grain))),.00122,.614)
        m.feed(sh.inputs['Coat Weight'],mul(.36,add(1.,mul(join,-1.))))
        m.feed(sh.inputs['Coat Roughness'],m.remap(dirt,.13,.598,.239,.081))
    if cat==28:
        # Quarter-cut timber, long grain and individual open pores under varnish.
        t=m.node('ObjectInfo').outputs['Random']
        seed=m.vec('ADD',pos,scaled((.767,1.071,-.117),t))
        warped=m.noise(m.vec('MULTIPLY',seed,(.73,7.24,4.07)),8.76,4)
        rings=m.image('oak',m.vec('MULTIPLY',seed,(.348,1.334,1.067)))
        streak=m.noise(m.vec('MULTIPLY',pos,(.136,1.413,1.2)),257.1,3)
        shade(merge(rings,.268),mul(m.remap(warped,.124,.759,.691,1.196),m.remap(streak,.088,.917,.671,1.123)))
        rough(m.remap(streak,.132,.806,.284,.473))
        m.feed(sh.inputs['Coat Weight'],.516)
        m.feed(sh.inputs['Coat Roughness'],m.remap(warped,.26,.668,.145,.251))
        m.bump(add(mul(warped,.48),streak),.00037,.291)

    if cat==31:
        # The scan runs vertically. Rotate its coordinates on rails, stiles and cut ends.
        axis=m.node('SeparateXYZ');m.feed(axis.inputs[0],pos)
        x,y,z=axis.outputs[:3]
        geo=m.node('NewGeometry')
        n=m.node('SeparateXYZ');m.feed(n.inputs[0],geo.outputs['Normal'])
        vertical=key in ('oakpanel','pearstile','vitrineline','oakstile')
        sloped=key in ('oakcut','lining')
        if vertical:
            a=add(x,y);b=z
        elif sloped:
            a=x;b=add(mul(m.val('ABSOLUTE',y),.829),mul(-.559,z))
        elif key=='blackpear':
            a=add(mul(.137,y),z);b=add(x,y)
        else:
            a=add(y,mul(z,.863));b=x
        r=m.node('ObjectInfo').outputs['Random']
        def xy(a,b):
            at=m.node('CombineXYZ');m.feed(at.inputs[0],a);m.feed(at.inputs[1],b);return at.outputs[0]
        offset=sum(map(ord,key))%29/13.
        u=add(mul(a,1.046 if vertical else .943),add(mul(r,.724),offset))
        v=add(mul(b,.532 if sloped else .465),mul(-.593,r))
        wav=m.noise(xy(mul(u,3.285),v),3.71,4)
        coord=xy(add(u,mul(wav,.013)),v)
        skin=m.image('veneer',coord,False);pore=m.image('pores',coord,False)
        density=mul(m.remap(skin,.053,.436,.558,1.549),m.remap(wav,.156,.856,.818,1.198))
        hair=m.noise(xy(u,mul(.108,v)),378.4,3)
        veins=mul(m.remap(hair,.161,.768,.827,1.128),m.remap(pore,.21,.812,.811,1.157))
        knots=m.remap(m.noise(coord,6.07,4),.139,.825,.931,1.071)
        shade(c,mul(density,mul(knots,veins)))
        rough(m.remap(pore,.186,.823,.147,.399))
        m.feed(sh.inputs['IOR'],1.477)
        m.feed(sh.inputs['Coat Weight'],.603 if key not in ('oakpanel','vitrineline') else .356)
        m.feed(sh.inputs['Coat Roughness'],m.remap(wav,.241,.757,.085,.177))
        m.bump(add(mul(hair,.287),add(mul(pore,.721),mul(wav,.423))),.000314,.339)
    if cat==32:
        ax=m.node('SeparateXYZ');m.feed(ax.inputs[0],pos)
        x,y,z=ax.outputs[:3]
        p=add(x,mul(.876,y));t=add(y,z)
        grain=m.noise(pos,458.,2)
        def halo(angle):
            return m.val('SINE',angle)
        weave=mul(halo(mul(p,5329.)),halo(mul(t,6018.)))
        warp=halo(add(mul(p,138.),mul(halo(mul(t,188.)),1.726)))
        weft=halo(add(mul(t,124.),mul(halo(mul(p,165.)),2.691)))
        silk=mul(weft,warp)
        shad=mul(m.remap(grain,.19,.81,.821,1.081),m.remap(silk,-1.,1.,.876,1.083))
        shade(c,mul(shad,add(1.,mul(.091,weave))))
        rough(m.remap(silk,-1.,1.,.419,.697))
        m.feed(sh.inputs['Sheen Weight'],.248)
        m.bump(add(grain,add(mul(weave,.271),mul(silk,.437))),.000184,.313)


def diffuser(m,sh,kind,watts):
    """The frosted disc is the only visible luminous surface on a downlight.
    Its angular falloff follows the face, so it works from either aisle and in reflections."""
    geom=m.node('NewGeometry')
    tex=m.node('TexCoord').outputs['UV']
    dot=m.node('VectorMath',operation='DOT_PRODUCT')
    m.feed(dot.inputs[0],geom.outputs['True Normal']);m.feed(dot.inputs[1],geom.outputs['Incoming'])
    cosine=m.val('ABSOLUTE',dot.outputs['Value'])
    mul=lambda a,b:m.val('MULTIPLY',a,b)
    if kind==33:
        radius=m.node('VectorMath',operation='DISTANCE')
        m.feed(radius.inputs[0],tex);m.feed(radius.inputs[1],(.5,.5,0.))
        rim=m.remap(radius.outputs['Value'],.206,.498,1.,.512)
        direct=m.remap(m.val('POWER',cosine,2.15),.044,.913,.126,1.)
        glow=mul(rim,direct)
    else:
        split=m.node('SeparateXYZ');m.feed(split.inputs[0],tex)
        end=m.val('ABSOLUTE',m.val('SUBTRACT',split.outputs[0],.5))
        side=m.val('ABSOLUTE',m.val('SUBTRACT',split.outputs[1],.499))
        taper=m.remap(end,.452,.4999,1.,.289)
        edge=m.remap(side,.173,.50,1.,.352)
        spread=m.remap(cosine,.089,.823,.646,1.)
        glow=mul(taper,mul(edge,spread))
    m.feed(sh.inputs['Emission Strength'],mul(glow,watts))
    m.feed(sh.inputs['Specular IOR Level'],.278)

