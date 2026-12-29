"""Recompute the aggregate audit, matched bounds and manuscript displays."""
from pathlib import Path
import math
import argparse
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scripts.evaluate_run_sensitivity import summarize
from src.stats.run_vindr_statistics import read_yaml
from src.stats.run_threshold_repairability import read_csv

def table(name):
    return pd.read_csv("results/"+name+".csv")

def compare():
    d=table("froc_annotation_v1/exact_deletions")
    e=table("froc_annotation_v1/envelopes")
    e=e[e['mode']=='deletions'].rename(columns={'edits':'deletions'})
    keys=['dataset','entity','deletions','budget','original_references']
    z=d.merge(e,on=keys,validate='one_to_one',suffixes=('_exact','_bound'))
    assert len(z)==len(d)==60
    assert (z.lower_bound<=z.lower_exact+1e-12).all() and (z.upper_bound>=z.upper_exact-1e-12).all()
    assert all(math.comb(n,q)==k for n,q,k in zip(d.original_references,d.deletions,d.cases))
    z['width_bound']=z.upper_bound-z.lower_bound
    z['width_exact']=z.upper_exact-z.lower_exact
    z['excess_width']=z.width_bound-z.width_exact
    z['fraction_removed']=z.excess_width/z.width_bound.replace(0,np.nan)
    return z[keys+['lower_bound','lower_exact','upper_exact','upper_bound','width_bound','width_exact','excess_width','fraction_removed']]

def check():
    t=table("threshold_repairability_v2/per_run")
    v=table("vindr_external_v1/statistics/per_run")
    f=table("froc_annotation_v1/per_run")
    keys=['dataset','detector','seed']
    assert len(t)==len(f)==100 and len(v)==20 and len(t.budget.unique())==5
    np.testing.assert_allclose(t.threshold_ceiling+t.budget_barrier+t.assignment_gap+t.unavailable_geometry,1,rtol=0,atol=1e-12)
    z=t.merge(f,on=keys+['budget'],validate='one_to_one')
    assert len(z)==100
    np.testing.assert_allclose(z.threshold_ceiling,z.tp/z.references,rtol=0,atol=1e-12)
    assert (z.fp<=z.fp_budget).all()
    for b,a in t.groupby('budget'):
        c=a.merge(v,on=keys,validate='one_to_one')
        assert len(c)==20
        np.testing.assert_allclose(c.threshold_ceiling,c[f'froc_{b:g}'],rtol=0,atol=1e-12)
        np.testing.assert_allclose(c.historical_recall,c.primary_recall,rtol=0,atol=1e-12)
    p=table('threshold_repairability_v2/perturbations')
    g=p.groupby(keys+['family','level','replicate'],dropna=False)
    assert len(p)==2900 and len(g)==580 and (g.budget.nunique()==5).all()
    assert (t.assignment_gap.abs()<1e-12).all()
    cfg=read_yaml(Path('configs/run_sensitivity_v1.yaml'))
    support=[x for x in read_csv(Path(cfg['support_runs'])) if x['arm']==cfg['support_arm']]
    for frame,name in zip(summarize(read_yaml(Path(cfg['protocol'])),read_csv(Path(cfg['cutoff_runs'])),support),['omissions','summary']):
        pd.testing.assert_frame_equal(pd.DataFrame(frame),table('run_sensitivity_v1/'+name),check_exact=False,rtol=0,atol=1e-12,check_dtype=False)
    a=t[t.budget==.25].merge(v,on=keys)
    print(a.groupby(['dataset','detector'])[['ap50','primary_recall','threshold_ceiling','geometry_ceiling','unavailable_geometry']].mean().to_string())
    print(pd.DataFrame(support).astype({'budget':float,'full_cohort_upper':float}).query('budget==0.25').groupby('detector').full_cohort_upper.mean())
    print(compare().query('budget==0.25 and entity=="faster_rcnn-yolo11s"').to_string(index=False))
    ci=table('vindr_external_v1/statistics/intervals')
    ci=ci[(ci.dataset=='external')&(ci.estimand=='training_procedure')&ci.metric.str.startswith('froc_')]
    assert len(ci)==5 and ((ci.difference_ci_low<=0)&(ci.difference_ci_high>=0)).sum()==4
    print('Verified 100 endpoints, 580 interventions, 50 omissions and 60 matched bound comparisons.')

def figures(out):
    out.mkdir(exist_ok=True,parents=True)
    compare().to_csv(out/'tightness.csv',index=False,lineterminator='\n')
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'froc','axes.titleweight':'bold','axes.titlelocation':'left','text.color':'#142f40','axes.labelcolor':'#142f40'})
    def save(name):
        for ext in ['pdf','svg','png']:
            meta={'CreationDate':None,'ModDate':None} if ext=='pdf' else {'Date':None} if ext=='svg' else {}
            plt.savefig(out/f'{name}.{ext}',dpi=320,metadata=meta,bbox_inches='tight',pad_inches=.05)
        plt.close()
    pairs=[('faster_rcnn','Faster R-CNN','#00689b','o'),('yolo11s','YOLO11s','#ad4a08','s')]
    t=table('threshold_repairability_v2/per_run')
    v=table('vindr_external_v1/statistics/per_run')
    ci=table('vindr_external_v1/statistics/intervals')
    d=table('froc_annotation_v1/exact_deletions')
    def panels(h=2.7):
        return plt.subplots(1,2,figsize=(7.85,h),layout='constrained')[1]
    for mode in ['repairability','transport','froc','deletion']:
        axs=panels(3 if mode=='transport' else 2.7)
        for ax,dom,title in zip(axs,['internal','external'],['RSNA','VinDr-CXR']):
            a=t[(t.budget==.25)&(t.dataset==dom)]
            ax.set_title(title);ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
            for i,(det,name,col,m) in enumerate(pairs):
                w=a[a.detector==det]; r=v[(v.dataset==dom)&(v.detector==det)]
                if mode=='repairability':
                    pos=0
                    for k,color,hat in [('threshold_ceiling',col,''),('budget_barrier','#d5e0e5','//'),('unavailable_geometry','#f7f7f7','..')]:
                        x=w[k].mean()*100
                        ax.barh(1-i,x,left=pos,height=.45,color=color,hatch=hat,edgecolor='#45545b',lw=.6)
                        ax.text(max(3,min(97,pos+x/2)),1-i+.31,f'{x:.1f}',ha='center',fontsize=9)
                        pos+=x
                    ax.set(xlim=(0,100),ylim=(-.45,1.66),yticks=[0,1],yticklabels=['YOLO','Faster'],xlabel='Reference boxes (%)')
                if mode=='transport':
                    for j,k in enumerate(['primary_recall','primary_fp_per_image']):
                        z=ci[(ci.dataset==dom)&(ci.estimand=='training_procedure')&(ci.metric==k)].iloc[0]
                        f='ab'[i];x=j+(.12 if i else -.12)
                        ax.scatter(x+np.linspace(-.035,.035,len(r)),r[k],s=13,color=col,alpha=.52,marker=m)
                        ax.plot([x,x],[z[f+'_ci_low'],z[f+'_ci_high']],color=col,lw=1.6)
                        ax.plot(x,z[f+'_estimate'],marker=m,ms=7,color=col,mec='black',label=name if j==0 else None)
                    ax.set(xticks=[0,1],xticklabels=['Recall','FP/image'],xlim=(-.48,1.48),ylim=(0,None))
                if mode=='froc':
                    w=t[(t.detector==det)&(t.dataset==dom)]
                    for _,z in w.groupby('seed'):
                        ax.plot(z.budget,z.threshold_ceiling*100,color=col,alpha=.22,lw=.9)
                    z=w.groupby('budget').threshold_ceiling.mean()
                    ax.plot(z.index,z.values*100,color=col,marker=m,linestyle='--' if i else '-',label=name,lw=2)
                    ax.set_xscale('log',base=2)
                    ax.set(xticks=z.index,xticklabels=[f'{b:g}' for b in z.index],xlabel='FP/image budget',ylabel='Best recall (%)',ylim=(0,None))
                if mode=='deletion':
                    u=d[(d.dataset==dom)&(d.budget==.25)&(d.deletions==i+1)].set_index('entity')
                    f,y,p=[u.loc[k] for k in ['faster_rcnn','yolo11s','faster_rcnn-yolo11s']]
                    for j,(lo,hi) in enumerate([(p.lower,p.upper),(f.lower-y.upper,f.upper-y.lower),(p.independent_lower,p.independent_upper)]):
                        yy=5-3*i-j
                        ax.plot([lo*100,hi*100],[yy]*2,lw=2.6,color=['#00689b','#476958','#ad4a08'][j],marker=['o','s','^'][j],ms=5)
                    ax.set(yticks=[5,4,3,2,1,0],yticklabels=['1 · All','Detector','Run','2 · All','Detector','Run'],xlabel='Recall difference (pp)',ylim=(-.55,5.55))
            if mode=='deletion':
                diff=a.groupby('detector').threshold_ceiling.mean()
                ax.axvline((diff.faster_rcnn-diff.yolo11s)*100,color='0.35',ls='--',lw=1)
        if mode in ['transport','froc']:axs[0].legend(frameon=False,fontsize=8)
        save(mode)
    c=table('froc_annotation_v1/contrasts')
    for ax,(det,name,col,m) in zip(panels(),pairs):
        r=c[(c.detector==det)&(c.budget==.25)&(c.endpoint=='lower')]
        ax.axhline(0,color='0.35',ls='--')
        ax.fill_between(r.external_edits,100*r.lower,100*r.upper,color=col,alpha=.16)
        ax.plot(r.external_edits,r.point*100,color=col,marker=m,ms=4)
        ax.set_title(name)
        ax.set(xlabel='Allowed external edits',ylabel='Gap lower bound (pp)')
    save('bounds')
    from matplotlib.patches import FancyBboxPatch
    fig,ax=plt.subplots(figsize=(8,3.8));ax.axis('off')
    def cell(x,y,w,h,t,color='#e8f2f6'):
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.008',fc=color,ec='#56758a',lw=.7))
        ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=9,linespacing=1.3)
    def arrow(a,b):
        ax.annotate('',b,a,arrowprops={'arrowstyle':'->','color':'#30495e','lw':1.2})
    cell(.02,.81,.96,.15,'RSNA  ·  26,684 exams   →   5,000 selected   ·   21,684 outside compute scope\n2,136 patient groups   /   no overlap between partitions')
    for j,(s,y) in enumerate([('Training   ·   3,500\nFive runs per pipeline',.02),('Validation   ·   750\nSelect weights and cutoffs',.35),('Internal test   ·   750\n268 reference boxes',.68)]):
        cell(y,.56,.30,.15,s)
        arrow((y+.15,.8),(y+.15,.72))
    cell(.02,.29,.45,.16,'Ten frozen checkpoints\nFaster R-CNN and YOLO11s')
    cell(.53,.29,.45,.16,'Frozen models on 3,000 VinDr images\n84 positive images   /   95 boxes','#fff0de')
    arrow((.17,.55),(.17,.46));arrow((.43,.55),(.43,.46));ax.plot([.50,.69],[.47,.55],color='#30495e',lw=1);arrow((.50,.47),(.50,.19))
    cell(.02,.02,.96,.16,'Post-hoc analysis of both test cohorts   ·   fixed candidate sets\nRecall ceilings   /   shared edits   /   observation and run resampling','#e8f2ea')
    arrow((.25,.28),(.25,.19));arrow((.74,.28),(.74,.19))
    save('workflow')
    fig,ax=plt.subplots(figsize=(8,1.42));ax.axis('off')
    for y,name,a,b in [(.6,'Detector A','X','Y'),(.12,'Detector B','Y','X')]:
        ax.text(0,y+.11,name,va='center',weight='bold')
        for x,t in [(.20,a),(.40,b)]:
            cell(x,y,.14,.23,t,'#c7e4f0' if t=='X' else '#ffe3cb')
        arrow((.35,y+.11),(.39,y+.11))
        ax.text(.6,y+.11,'Delete X   →   '+('0 hits' if a=='X' else '1 hit')+' at zero FP',va='center')
    save('example')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--figures',type=Path)
    opt=parser.parse_args()
    check()
    if opt.figures:
        figures(opt.figures)
