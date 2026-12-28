"""Regenerate Figure 3 from the structure estimates and published Elo summaries."""
from pathlib import Path
import os, tempfile
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
import numpy as np
from scipy.stats import spearmanr

def serif(tmp):
    """Use the template's Libertine. Convert a temporary subset to TrueType
    for correct Type 42 embedding by Matplotlib's PDF backend on macOS."""
    from fontTools import subset
    from fontTools.ttLib import TTFont, newTable
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.cu2quPen import Cu2QuPen
    dirs=[Path.home()/'Library/Caches/TectonicProject.Tectonic/bundles/data',
          Path.home()/'.cache/Tectonic/bundles/data']
    if 'LIBERTINE_DIR' in os.environ:
        dirs.insert(0,Path(os.environ['LIBERTINE_DIR']))
    folder=next((f.parent for d in dirs for f in d.glob('**/LinLibertine_R.otf')
                 if (f.parent/'LinLibertine_RB.otf').exists()),None)
    if not folder:
        print('Linux Libertine unavailable. Using STIXGeneral. Set LIBERTINE_DIR to reproduce.')
        return 'STIXGeneral'
    for subfamily in ('R','RB'):
        font=TTFont(folder/('LinLibertine_'+subfamily+'.otf'))
        options=subset.Options()
        options.drop_tables+=['FFTM','GPOS','GSUB','GDEF']
        keep=subset.Subsetter(options=options)
        keep.populate(unicodes=list(range(32,127))+list(map(ord,'−–ρτΔα×≤≥·′')))
        keep.subset(font)
        glyphs=font.getGlyphSet()
        quad=newTable('glyf')
        quad.glyphs={}
        for name in font.getGlyphOrder():
            pen=TTGlyphPen(None)
            glyphs[name].draw(Cu2QuPen(pen,max_err=.35,reverse_direction=True))
            quad.glyphs[name]=pen.glyph()
        font['glyf']=quad
        font['loca']=newTable('loca')
        del font['CFF ']
        font.sfntVersion='\x00\x01\x00\x00'
        font['maxp'].tableVersion=0x10000
        font['maxp'].maxZones=1
        for tag in ('maxTwilightPoints','maxStorage','maxFunctionDefs','maxInstructionDefs',
                    'maxStackElements','maxSizeOfInstructions'):
            setattr(font['maxp'],tag,0)
        font['post'].formatType=3.0
        path=Path(tmp)/('LinLibertine_'+subfamily+'.ttf')
        font.save(path)
        fm.fontManager.addfont(path)
    return fm.FontProperties(fname=str(Path(tmp)/'LinLibertine_R.ttf')).get_name()

INK='#20272D'
DARK='#455360'
GRAY='#657583'
FAINT='#D9E0E5'
TEAL='#006D64'
def canvas(w,h):
    mpl.rcParams.update({'ytick.direction':'in','ytick.major.width':.75,'mathtext.fontset':'stix'})
    mpl.rcParams.update({'font.family':FAMILY,'font.size':9,'axes.titlesize':9.5,
        'axes.labelsize':9.5,'xtick.labelsize':8.5,'ytick.labelsize':8.5,
        'text.color':INK,'axes.labelcolor':INK,'axes.edgecolor':GRAY,
        'xtick.color':INK,'ytick.color':INK,'axes.linewidth':.55,
        'axes.unicode_minus':True,'xtick.top':False,'ytick.right':False,
        'xtick.minor.visible':False,'ytick.minor.visible':False,
        'xtick.major.size':2.4,'ytick.major.size':0,'xtick.major.width':.55,
        'xtick.direction':'out','xtick.major.pad':3.3,'ytick.major.pad':4,
        'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
        'legend.frameon':False,'legend.fontsize':8.5,'lines.linewidth':1.15,
        'pdf.fonttype':42,'pdf.compression':6,'svg.fonttype':'path',
        'savefig.bbox':None,'savefig.facecolor':'white','figure.facecolor':'white'})
    return plt.figure(figsize=(w/72,h/72),dpi=144)

def axes(f,x,y,w,h):
    fw,fh=f.get_size_inches()*72
    return f.add_axes([x/fw,y/fh,w/fw,h/fh])
def structure(rr, out):
    rho=spearmanr(*[[float(r[k]) for r in rr] for k in ('tau','elo')]).statistic
    assert len(rr)==12 and round(rho,3)==-.196
    f=canvas(479,163)
    ax=axes(f,34,29,441,130)
    ax.set(xlim=(.055,.51),ylim=(.259,1.068),xticks=[.1,.2,.3,.4,.5],
           yticks=[.3,.4,.5,.6,.7,.8,.9,1.])
    ax.set_xlabel('Cyclic share of squared payoff margins  τ',labelpad=2)
    ax.set_ylabel('Cross-period Elo agreement  ρ',labelpad=4)
    ax.grid(axis='y',color=FAINT,lw=.45)
    ax.set_axisbelow(True)
    offsets={'Snake 1v1':(-6,0,'right'),'Snake 3v3':(-6,0,'right'),
        'GRF 11v11':(-7,12,'right'),'GRF 5v5':(-4,-15,'center'),
        'Delivery':(0,11,'center'),'Gobang':(10,10,'left'),
        'Running':(6,0,'left'),'Integrated':(6,0,'left'),
        'Table Hockey':(-6,0,'right'),'Reversi':(-6,0,'right'),
        'Wrestling':(8,0,'left'),'Football':(8,0,'left')}
    for r in rr:
        name=r['game']
        x,y=float(r['tau']),float(r['elo'])
        focus=name in ('Wrestling','Football')
        dx,dy,ha=offsets[name]
        ax.plot(x,y,marker='D' if focus else 'o',color=TEAL if focus else GRAY,
                ms=6.2 if focus else 4.8,mec='white',mew=.65,zorder=3)
        s=f'{name}   {y:.3f}' if focus else name
        ax.annotate(s,(x,y),xytext=(dx,dy),textcoords='offset points',
                    ha=ha,va='center',color=TEAL if focus else DARK,
                    fontsize=10.4 if focus else 9.2,weight='bold' if focus else 'normal',
                    bbox=dict(fc='white',ec='none',pad=.32),
                    arrowprops=dict(arrowstyle='-',color=GRAY,lw=.55,shrinkA=.9,shrinkB=3.2) if dy else None)
    ax.text(.987,.965,f'Across {len(rr)} environments',ha='right',va='top',transform=ax.transAxes,
            fontsize=9.6,weight='bold',bbox=dict(fc='white',ec='none',pad=1))
    ax.text(.987,.855,f'Spearman correlation   {rho:.3f}'.replace('-','−'),
            ha='right',va='top',transform=ax.transAxes,fontsize=9.6,
            bbox=dict(fc='white',ec='none',pad=1))

    for fmt in ('pdf','svg'):
        f.savefig(out/('fig3.'+fmt),transparent=False,metadata={'Creator':'Jidi analysis / Matplotlib'})
    plt.close(f)

def draw(records, out):
    global FAMILY
    with tempfile.TemporaryDirectory() as tmp, mpl.rc_context():
        FAMILY=serif(tmp)
        structure(records, out)
        print('Figure 3 font',FAMILY)
