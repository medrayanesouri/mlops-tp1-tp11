import sys, pandas as pd
f=sys.argv[1] if len(sys.argv)>1 else 'data/transactions.csv'
df=pd.read_csv(f); erreurs=[]
cols={'montant','anciennete','freq_24h','nuit','fraude'}
if not cols.issubset(df.columns):erreurs.append('colonnes absentes : '+str(cols-set(df.columns)))
if df.isna().any().any():erreurs.append('valeurs manquantes : '+str(int(df.isna().sum().sum())))
if cols.issubset(df.columns):
    if (df.montant<=0).any():erreurs.append('montants <= 0 : '+str(int((df.montant<=0).sum())))
    if not df.nuit.isin([0,1]).all():erreurs.append('nuit doit valoir 0 ou 1')
    if not (df.freq_24h>=1).all():erreurs.append('freq_24h doit etre >= 1')
    if not df.fraude.isin([0,1]).all():erreurs.append('fraude doit valoir 0 ou 1')
    if not .01<=df.fraude.mean()<=.5:erreurs.append('taux de fraude hors limites')
if erreurs:
    print('VALIDATION ECHOUEE');print('\n'.join(erreurs));sys.exit(1)
print(f'Validation OK : {len(df)} lignes, fraude {df.fraude.mean():.1%}')
