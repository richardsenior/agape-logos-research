from _verification import *

def check():
    unit=native('v045',['-m','unittest','discover','-s','tests','-v'],'unit_tests')
    exact=native('v045',['independent_audit.py','--output','packaging_math.json'],'math_audit',['packaging_math.json'])
    worlds={}
    for world,dimension in [('harmonics',1),('quasi',2)]:
        native('v045',['synthetic_experiments.py','--world',world],world)
        report=read(OUT/f'{world}_stdout.txt')
        save(OUT/f'{world}.json',report)
        assert report['intrinsic_atlas_dimension']==dimension and report['integrity_verified']
        worlds[world]=report
    return {'unit_tests':unit,'mathematical_audit':exact,'fresh_worlds':worlds,'scope':'Świeże 15 testów jednostkowych, audyt matematyczny i dwa świadki harmoniczny/quasiokresowy. Pozostałe światy i stress są historycznymi wynikami w source.'}

if __name__=='__main__':finish(check)
