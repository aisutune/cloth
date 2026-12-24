import subprocess,glob,sys
def go(tag,names,w,ek=('',' / arka')):
    a=[]
    for n in names:
        for v in 'ab': a+=['(',f'T/{n}_{v}.png','-background','#8b9096','-alpha','remove','-gravity','south','-font','DejaVu-Sans','-pointsize','20','-fill','white','-annotate','+0+6',n[3:]+ek['ab'.index(v)],')']
    subprocess.run(['montage',*a,'-tile',f'{w}x','-geometry','420x+4+4','-background','#5c6168',f'T/_{tag}.png'],check=True)
J=[f'{n}_{s}' for n in ('01_kol_yana_kaldir','02_kol_one_uzat','03_kol_yukari') for s in ('SOL','SAG')]
go('kol1',J,4); go('kol2',[f'{n}_{s}' for n in ('04_dirsek_bukme_90','05_bilek_bukme_45','06_kol_asagi') for s in ('SOL','SAG')],4)
go('bacak',[f'{n}_{s}' for n in ('07_kalca_one_60','08_diz_bukme_90','09_bacak_yana_30') for s in ('SOL','SAG')],4); go('govde',['10_govde_donus_30','11_govde_egilme_35','12_govde_yana_20'],2)
go('takim',['13_takim_kalca_60_SOL','13_takim_kalca_60_SAG'],4,('',' / on'))
