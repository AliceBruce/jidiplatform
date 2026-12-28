"""Rebuild the vector workflow, recency series and ablation chart."""
from pathlib import Path
from datetime import datetime
import csv, hashlib, json, os, sys, tempfile
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.ticker import PercentFormatter
from matplotlib.patches import Rectangle
import numpy as np
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'output'/'figures'
OUT.mkdir(parents=True,exist_ok=True)
def read(file):
    with (ROOT/'data'/file).open() as f:
        return list(csv.DictReader(f))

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
BASE=['#000000','#0072B2','#D55E00']
BLUE,ORANGE=BASE[1:3]
NAVY='#005E91'
RUST='#A8430B'
TEAL='#006D64'
BOOK={}
def canvas(w,h):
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
def surface(w,h):
    f=canvas(w,h)
    ax=axes(f,0,0,w,h)
    ax.set(xlim=(0,w),ylim=(0,h))
    ax.axis('off')
    return f,ax
def label(ax,x,y,s,sz=9,c=INK,weight='normal',align='center',**kw):
    return ax.text(x,y,s,fontsize=sz,va='center',ha=align,weight=weight,color=c,**kw)
def finish(fig,n,source,detail):
    fig.canvas.draw()
    renderer=fig.canvas.get_renderer()
    for t in fig.findobj(mpl.text.Text):
        if not t.get_visible() or not t.get_text():continue
        if not fig.bbox.padded(.5).contains(*t.get_window_extent(renderer).get_points()[0]) or not fig.bbox.padded(.5).contains(*t.get_window_extent(renderer).get_points()[1]):
            print('Check text bounds',n,t.get_text(),t.get_window_extent(renderer).bounds)
    for fmt in ['pdf','svg']:
        fig.savefig(OUT/f'fig{n}.{fmt}',transparent=False,metadata={'Creator':'Jidi analysis / Matplotlib'})
    BOOK[str(n)]={'input':source,'sha256':hashlib.sha256((ROOT/'data'/source).read_bytes()).hexdigest(),
                  'points':list(np.round(72*fig.get_size_inches(),1)),'summary':detail}
    plt.close(fig)

def overview():
    """A submission in two roles. A rank comparison and a matched revision pair."""
    source='framework.json'
    d=json.loads((ROOT/'data'/source).read_text())
    f,ax=surface(490,166)
    from matplotlib.path import Path as MPath
    from matplotlib.patches import PathPatch, FancyBboxPatch
    orange='#BF500F'
    blue='#006DA4'
    steel='#3A5061'
    muted='#637786'
    def arrow(x,y,X,Y,c=muted,w=1.1):
        ax.annotate('',(X,Y),(x,y),arrowprops=dict(arrowstyle='-|>',lw=w,
            mutation_scale=9,shrinkA=0,shrinkB=0,color=c))
    def line(x,y,X,Y,c=muted,w=.8,**kw):
        ax.plot([x,X],[y,Y],color=c,lw=w,solid_capstyle='round',**kw)
    def mark(x,y,c,shape='o',sz=4.3,hollow=False,edge=.78,z=5):
        ax.plot(x,y,marker=shape,ms=sz,mec=c,mfc='white' if hollow else c,
                mew=edge,ls='none',zorder=z)
    def star(x,y,size):
        mark(x,y,'white','*',size+.9,edge=1.45,z=6)
        mark(x,y,TEAL,'*',size,edge=.65,z=7)
    def tile(x,y,t,w=12,h=11,c=steel,light=False,sz=8.6):
        ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=0,rounding_size=1.65',
                                    fc='white' if light else c,ec=c,lw=.86,zorder=3))
        label(ax,x,y,t,sz,c if light else 'white','bold',zorder=5)
    def grid(x,y,n,c,shape='o',width=5,dx=7.5,dy=7.5,sz=4.55,hollow=False,withstar=False):
        nr=int(np.ceil(n/width))
        for i in range(n):
            xx=x+dx*((i%width)-(width-1)/2)
            yy=y+dy*((nr-1)/2-(i//width))
            if withstar and i==width+2: star(xx,yy,9.45)
            else:mark(xx,yy,c,shape,sz,hollow,edge=.72 if hollow else .38)
    # A real policy version from the December replay reappears in the recent pool.
    label(ax,53,156,'A new submission',10.9,INK,'bold')
    label(ax,53,137,'As a target',9.45,TEAL,'bold')
    star(27,118,19)
    label(ax,47,118,'vs',9.1,DARK)
    grid(76,118,d['replay_pool'],muted,hollow=True,dx=6.7,dy=6.7,sz=4.05)
    ax.add_patch(PathPatch(MPath([(27,106),(27,87),(76,92),(76,73)],
                 [MPath.MOVETO]+[MPath.CURVE4]*3),fc='none',ec=TEAL,lw=1.2))
    arrow(76,74,76,67,TEAL,1.2)
    tile(27,55,'A',15,14,sz=10)
    label(ax,47,55,'vs',9.1,DARK)
    star(76,55,19)
    label(ax,53,34,'As an opponent',9.45,TEAL,'bold')
    # Two uses of the versioned match archive.
    for y,c in [(123,orange),(53,blue)]:
        ax.add_patch(PathPatch(MPath([(103,87),(115,87),(111,y),(127,y)],
                     [MPath.MOVETO]+[MPath.CURVE4]*3),fc='none',ec=c,lw=1.25))
        arrow(126,y,135,y,c,1.25)
    mark(103,87,steel,sz=3.35)
    line(140,91,470,91,'#CBD6DC',.6)
    label(ax,243,156,'Evolving ranking pool',10.6,RUST,'bold')
    label(ax,433,156,'Relative order',10.6,RUST,'bold')
    label(ax,243,80,"One user's progress",11.5,NAVY,'bold')
    label(ax,433,80,'Fixed reference opponents',9.0,NAVY,'bold')
    for j,x in enumerate([179,307]):
        # Three labelled targets keep their identities in both pools.
        for k,name in enumerate('ABC'):
            tile(x-26,124+(1-k)*13,name,w=12,h=10.5)
        label(ax,x-10,123,'vs',9.1,DARK)
        grid(x+18,123,d['recent_pool' if j else 'old_pool'],orange,hollow=not j,withstar=bool(j),dx=8,dy=8)
        label(ax,x+6,99,['Older pool','Recent pool'][j],9.6,INK)
        # Same panel from observed matches, with all non-panel opponents in grey.
        tile(x-26,53,'v'+str(j+1),19.5,16,light=not j,sz=10.2)
        label(ax,x-8,53,'vs',9.1,DARK)
        grid(x+19,61,d['panel'],blue,'D',dx=7.8,dy=7,sz=4.55)
        grid(x+19,44 if j else 49.8,d['late_only' if j else 'early_only'],'#929EA6',dx=7.8,dy=5.8,sz=3.55,hollow=True)
        label(ax,x+2,28,['Earlier version','Later version'][j],9.6,INK)
    for y,c in [(123,orange),(53,blue)]:
        arrow(225,y,257,y,c,1.25)
        arrow(353,y,380,y,c,1.25)
    # Only the relative order within the displayed triplet is drawn.
    ranks=np.asarray(d['rank_pairs'])
    positions=np.argsort(np.argsort(ranks,axis=0),axis=0)
    for k,s in enumerate('ABC'):
        ya,yb=123+15*(1-positions[k])
        line(411,ya,455,yb,orange,1.28)
        tile(403,ya,s,12,11,steel,True)
        tile(463,yb,s,12,11,steel,True)
    # No selected user's score trajectory is presented as a general result.
    grid(433,58,d['panel'],blue,'D',dx=8.1,dy=7.7,sz=5)
    label(ax,433,36,'score(v2) − score(v1)',9.8,NAVY)
    # Feedback is a possible action, not a causal inference from a timestamp.
    fb=MPath([(475,123),(486,123),(486,116),(486,19),(486,8),(476,8),
              (14,8),(4,8),(4,18),(4,109),(4,118),(12,118)], [1,3,3,2,3,3,2,3,3,2,3,3])
    ax.add_patch(PathPatch(fb,fc='none',ec=muted,lw=.9,ls=(0,(4,2.7))))
    line(475,53,486,53,muted,.9,ls=(0,(4,2.7)))
    arrow(11,118,15.5,118,muted,.95)
    label(ax,252,8,'Revise and resubmit',9.65,DARK,'bold',bbox=dict(fc='white',ec='none',pad=3))
    finish(f,1,source,'Same Snake version as a replay target and recent opponent. Relative order of three untied targets under two pools. Separate example of two revisions matched on ten opponent versions. Dashed return path is optional.')

def recency():
    rr=read('recency.csv')
    dates=[datetime.fromisoformat(r['quarter_end']) for r in rr]
    f=canvas(235,134)
    ax=axes(f,26,16,205,100)
    ax.set(xlim=(datetime(2021,2,1),datetime(2026,11,1)),ylim=(0,1.04))
    ax.set_yticks([0,.25,.5,.75,1])
    ax.yaxis.set_major_formatter(PercentFormatter(1,0))
    ax.set_xticks([datetime(y,4,1) for y in range(2021,2027)],range(2021,2027))
    ax.grid(axis='y',lw=.45,color=FAINT)
    for d,style,col,mark,wide in [(365,'-',BLUE,'o',1.55),(180,(0,(5,2)),DARK,'s',.95),
                                 (90,(0,(1,1.6)),'#807264','^',1)]:
        vals=[float(r[f'fresh_{d}d']) for r in rr]
        ax.plot(dates,vals,ls=style,marker=mark,ms=3 if d==365 else 2.7,
                lw=wide,color=col,mfc=col if d==365 else 'white',mew=.65,
                zorder=4 if d==365 else 2,markevery=1 if d==365 else 2,label=f'{d} days')
        if d==365:
            assert round(vals[-1]*100,2)==4.83
            ax.annotate(f'{vals[-1]:.2%}',xy=(dates[-1],vals[-1]),xytext=(-3,24),
                        textcoords='offset points',ha='right',color=NAVY,fontsize=10,weight='bold',
                        arrowprops=dict(arrowstyle='-',lw=.75,color=BLUE,shrinkB=3))
    ax.legend(loc='lower center',bbox_to_anchor=(.46,1.0),ncol=3,handlelength=1.85,
              borderpad=.15,borderaxespad=.4,handletextpad=.45,columnspacing=1.2)
    finish(f,2,'recency.csv','Share within each age cutoff at every recorded snapshot, no smoothing.')


def ablation():
    key='cyclic_amplitude_marginal'
    rr=sorted(read('ablation.csv'),key=lambda r:-float(r[key]))
    v=lambda k: np.array([float(r[k]) for r in rr])
    start,end=v('baseline_loss_'+key),v('end_loss_'+key)
    cyc,arr,interaction=v(key),v('arrival_retention_marginal'),v('interaction')
    assert np.allclose(end-start,cyc) and len(rr)==8
    assert [sum(x>0) for x in (start,end,cyc,arr,interaction)]==[8,8,4,5,4]
    half=v('arrival_effect_at_half_amplitude')
    full=v('arrival_effect_at_full_amplitude')
    assert np.allclose(full-half,interaction) and np.allclose((full+half)/2,arr)
    f,ax=surface(488,240)
    # Panels a and b share one row per game. Keep the separate x scales labelled.
    ax.set_ylim(-74,166)
    ys=117-13.3*np.arange(8)
    segments=[(58,173),(195,286),(309,380),(405,476)]
    def rule(x0,x1,y,color=FAINT,lw=.55):
        ax.plot([x0,x1],[y,y],color=color,lw=lw,zorder=0,solid_capstyle='butt')
    label(ax,115,158,'(a)  Effect on disagreement',10.3,INK,'bold')
    label(ax,336,158,'(b)  Effects on growth in disagreement',10.3,INK,'bold')
    rule(51,181,150,GRAY)
    rule(188,486,150,GRAY)
    label(ax,115,141,'Cyclic amplitude',9.4,INK,'bold')
    for xx,c,m,txt in ((76,INK,'o','Start'), (124,BLUE,'D','End')):
        ax.plot(xx,130,marker=m,mfc='white' if m=='o' else c,mec=c,mew=.95,ms=4.4)
        label(ax,xx+6,130,txt,8.4,DARK,'normal','left')
    for y,r in zip(ys,rr):
        label(ax,49,y,r['game'],9,INK,'bold' if r['game'] in ('Gobang','Delivery') else 'normal','right')
        for left,right in segments:
            rule(left,right,y)
    for j,((left,right),vals,name,lim) in enumerate(zip(segments[1:],[cyc,arr,interaction],
                      ['Cyclic amplitude','Newcomers','Interaction'],[.12,.04,.04])):
        z=(left+right)/2
        label(ax,z,141,name,9.4,INK,'bold')
        label(ax,z,130,f'{sum(vals>0)} of 8 positive',8.4,DARK)
        ax.plot([z,z],[ys[-1]-6,ys[0]+6],color=GRAY,lw=.7,zorder=1)
        assert np.max(abs(vals)) < lim
        for y,d in zip(ys,vals):
            col=BLUE if d>0 else ORANGE
            pos=z+d/lim*(right-z)
            ax.plot([z,pos],[y,y],color=col,lw=1.7,zorder=2,solid_capstyle='butt')
            ax.plot(pos,y,marker='>' if d>0 else '<',ms=5.8,mew=.35,mec='white',mfc=col,zorder=3)
        for x,s in [(left,f'−{lim:.2f}'),(z,'0'),(right,f'+{lim:.2f}')]:
            label(ax,x,5,s,8.0,DARK,align='center')
    left,right=segments[0]
    assert min(start)>0 and min(end)>0 and max(max(end),max(start))<.4
    for v_ in (0,.2,.4):
        x=left+v_/.4*(right-left)
        label(ax,x,5,f'{v_:g}',8.4,DARK)
        ax.plot([x,x],[ys[-1]-6,ys[0]+5],lw=.5,color=GRAY if v_==0 else FAINT,zorder=0)
    for y,a,b in zip(ys,start,end):
        u,w=left+a/.4*(right-left),left+b/.4*(right-left)
        ax.plot([u,w],[y,y],lw=1.35,color=GRAY,zorder=1)
        ax.plot(u,y,marker='o',ms=6.4,mec=INK,mfc='white',mew=.85,zorder=2)
        ax.plot(w,y,marker='D',ms=3.95,mew=.3,mec='white',mfc=BLUE,zorder=3)
    # Panel c opens the admission contrast into its two components. Both
    # rows share x = 0 and use exactly the same linear conversion in A.
    label(ax,1,-12,'(c)  Similar turnover, opposite effects on growth',10.3,INK,'bold','left')
    for x,symbol,color,name in ((290,'o',INK,'Half amplitude'),(394,'D',DARK,'Full amplitude')):
        ax.plot(x,-12,marker=symbol,ms=5.0,mfc='white' if symbol=='o' else color,mec=color,mew=.9)
        label(ax,x+7,-12,name,9,DARK,'normal','left')
    rule(1,486,-20,GRAY)
    label(ax,103,-29,'Reference turnover',9,INK,'bold')
    label(ax,321,-29,'Effect on growth as newcomer admission rises from 0.5 to 1',9,INK,'bold')
    zero=274
    label(ax,zero,-69,'0',8.4,DARK)
    ax.plot([zero]*2,[-64,-36],lw=.72,color=GRAY,zorder=1)
    for name,y in (('Gobang',-42.5),('Delivery',-58.5)):
        i=next(j for j,r in enumerate(rr) if r['game']==name)
        label(ax,49,y,name,9,INK,'bold','right')
        lo,hi=[float(rr[i]['turnover_q_'+lvl]) for lvl in ('half','full')]
        label(ax,103,y,f'{lo:.1%}  to  {hi:.1%}',9,INK)
        rule(160,482,y,FAINT,.50)
        x0,x1=zero+half[i]*3520,zero+full[i]*3520
        right=x1>x0
        color=BLUE if full[i]>0 else ORANGE
        rule(x0,x1,y,GRAY,1.3)
        ax.plot(x0,y,marker='o',ms=5.3,mew=.9,mec=INK,mfc='white',zorder=4)
        ax.plot(x1,y,marker='D',ms=5.2,mew=.55,mec='white',mfc=color,zorder=4)
        for is_full,x,val in ((False,x0,half[i]),(True,x1,full[i])):
            sign=1 if right==is_full else -1
            txt=(f'{val:+.3f}' if abs(val)>=.001 else f'{val:+.4f}').replace('-','−')
            fg=(NAVY if val>0 else RUST) if is_full else DARK
            label(ax,x+6*sign,y,txt,8.9,fg,'bold' if is_full else 'normal',
                  'left' if sign>0 else 'right',bbox=dict(boxstyle='square,pad=.08',fc='white',ec='none'))
    finish(f,4,'ablation.csv','Primary seed 20261125. All 77 windows, 500 paired draws/window before exclusions. '
        'a: half-to-full cyclic contrast on initial and final loss. b: marginal effects on A and their interaction. '
        'c: reference turnover and q effects on A at a=.5 and a=1. Both rows use a common linear scale across amplitudes.')


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp, mpl.rc_context():
        FAMILY=serif(tmp)
        overview()
        recency()
        ablation()
        (OUT/'manifest.json').write_text(json.dumps(BOOK,indent=2)+'\n')
        print('Figures 1, 2 and 4 written to output/figures.')
