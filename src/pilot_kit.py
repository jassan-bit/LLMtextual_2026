"""Prepare development double readings. Identifiers and empty fields only, no text in exports."""
from .common import *
import random
DEST=PRO/'annotation'
def kit():
    DEST.mkdir(exist_ok=True,parents=True)
    tr,va=[read(SPL/(k+'.csv')).sort_values('id_version') for k in ORDER[:2]]
    rng=random.Random(SEED)
    ids=tr.id_version.tolist();rng.shuffle(ids)
    practice=ids[:5]
    blind=ids[5:28]+va.id_version.tolist()
    assert len(set(practice+blind))==45
    lineage=pd.concat([tr.assign(stage='train'),va.assign(stage='validation')]).set_index('id_version')
    assert lineage.loc[practice+blind].group_id.nunique()==45
    attr=read(TAB/'documents.csv').set_index('version')
    schedule=[]
    blanks=[]
    for rd,sample in [('practice',practice),('double',blind)]:
        for reader in ('A','B'):
            order=list(sample);rng.shuffle(order)
            for i,doc in enumerate(order,1):
                item=lineage.loc[doc];aid=rd[:2].upper()+reader+str(i).zfill(2)
                schedule.append(dict(packet=aid,reader_slot=reader,round=rd,order=i,version=doc,stage=item.stage,group=item.group_id,words=attr.loc[doc,'words'],text_hash=item.sha256_version_textual))
                for d in DIM:
                    blanks.append(dict(packet=aid,dimension=d,rubric='v2',actor='',event='',obligation='',btc_link='',grade='',missing_fact='',sentence_ids='',quotes='',reason='',date_utc=''))
    save(schedule,DEST/'assignment.csv')
    z=pd.DataFrame(blanks)
    for role in ['A','B']:save(z[z.packet.str[2].eq(role)],DEST/('reader_'+role+'.csv'))
    save(pd.DataFrame([dict(version=doc,dimension=d,grade_A='',grade_B='',same_event_check='',consensus='',adjudicator='',reason='',date_utc='') for doc in blind for d in DIM]),DEST/'consensus.csv')
    save(pd.DataFrame(columns=['blind_item','claim','verdict','supporting_sentence_ids','accuracy_0_2','coverage_0_2','evidence_0_2','reader_slot','reviewed_utc']),DEST/'claims.csv')
    return pd.DataFrame(schedule)
def blind_responses(rows,private):
    """Use an independent custodian. Hidden key is not part of material for readers."""
    import secrets
    private=Path(private)
    if not private.is_relative_to(RAW):raise ValueError('Use a private directory under data/')
    private.mkdir(parents=True,exist_ok=True)
    random.SystemRandom().shuffle(rows)
    with (private/'key.jsonl').open('x') as key,(private/'review.jsonl').open('x') as file:
        for r in rows:
            tag=secrets.token_hex(12)
            key.write(json.dumps(dict(item=tag,model=r['model'],version=r['version'],run=r['run'],window=r['window']))+'\n')
            file.write(json.dumps(dict(item=tag,source=r['source'],answer=r['raw']),ensure_ascii=False)+'\n')
def local_packets():
    """Build packets for the two roles only with the original authorized local corpus."""
    assignment=read(DEST/'assignment.csv')
    assert set(assignment.stage)<={'validation','train'}
    good=set().union(*(set(read(SPL/(k+'.csv')).id_version) for k in ('train','validation')))
    ids=set(assignment.version)
    assert ids<=good
    source={}
    with (RAW/'corpus_btc_v1.csv').open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if r['id_version'] not in ids:continue
            assert r['uso_texto']=='texto_academico' and r['fuente_id']=='OP'
            source[r['id_version']]=numbered(r['titular'],r['texto_entregado'])
    for role in ['A','B']:
        selection=assignment.query('reader_slot==@role')
        with (RAW/('local_packet_'+role+'.jsonl')).open('x') as f:
            for row in selection.itertuples():f.write(json.dumps(dict(id=row.packet,document=source[row.version]),ensure_ascii=False)+'\n')
if __name__=='__main__':
    k=kit()
    print(k.groupby(['round','reader_slot','stage']).size())
    if '--private' in sys.argv:local_packets()
