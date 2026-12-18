
import pandas as pd

# Written by    David Saunders 
# Created       
# Last updated  
# Description:
# inputs: pubs, grants, objrels via SSMS
# 
# 
# Further development 1) To match on PMID and not just DOI 2)Only read data non corupted by kilo authored. Not sure whether to do here or in data prep.

# CHANGELOG
# 24/05/24: Filter off by funder + ref , not just funder.  Will not import where funder name is wrong or different (e.g. MRC - Heath Data UK, which is probably the same grant)

#OPEN RF GRANT PUBS

print('\n')
print('#Open RF pubs')
print('---------------------------------------')

df_RF = pd.read_csv('../input/rf_pubs.csv', encoding='utf-8-sig',parse_dates=True)
df_RF = df_RF.rename(columns={'ID': 'RF_ID'})
print('RF publication rows: ', len(df_RF.index))

df_RF1 = df_RF.loc[df_RF['DOI'].notnull()]
print('RF publication rows with DOI: ', len(df_RF1.index))


#OPEN SE PUBS AND CREATE A SET OF DOIs

print('\n')
print('#Open SE pubs')
print('---------------------------------------')

df_pubs = pd.read_csv('../input/se_pubs_sql.csv',usecols=['Publication ID', 'doi','Type'],encoding = 'Latin-1',dtype={'Publication ID': str})
df_pubs = df_pubs.rename(columns={'Publication ID':'ID','doi': 'DOI','Type':'Research output type'})
publist = df_pubs['DOI'].tolist()
print('SE pubs with DOI',(len(publist)))
pubset=set(publist)
print('Unique DOIs',(len(pubset)))
print('For info: number of deleted duplicate DoIs:', (len(publist)-len(pubset)))

#FILTER OFF PUBS ROWS NOT IN SE (BY DOI)
print('\n')
print('#Keep pubs in SE (by DOI)')
print('---------------------------------------')

df_1 = df_RF1.loc[df_RF1['DOI'].isin(pubset)]

print('RF grant-pub links (pubs in SE): ', len(df_1['DOI']))

# df_1.to_csv('output/pubsinSE.csv',  header=True)

#FILTER OFF GRANTS ROWS NOT IN SE



# ----------
# 
# #GET SET OF EXISTING GRANTS
# df_SEgrants = pd.read_csv('../input/se_grants_inst_sql.csv',dtype={'Proprietary ID': str})
# df_SEgrants['Proprietary ID'] = df_SEgrants['Proprietary ID'].astype(str)
# df_SEgrants['Proprietary ID'] = df_SEgrants['Proprietary ID'].str.strip()
# se_inst_propid_set = set(df_SEgrants['Proprietary ID'])
# 
# # COMPARE WITH EXISTING SET
# df_grantImportFile = df_R12.loc[df_R12['Oracle Project ID'].isin(se_inst_propid_set)== False]
# df_grantExists = df_R12.loc[df_R12['Oracle Project ID'].isin(se_inst_propid_set)== True]
# 
# 
# ------------------------


#OPEN SE GRANTS AND CREATE SET OF FUNDER REFS

print('\n')
print('#Open SE Grants')
print('---------------------------------------')
df_SEgrants = pd.read_csv('../input/se_grants_sql.csv',parse_dates=True,dtype={'ID': str})
# NEW
df_SEgrants['concat'] = df_SEgrants['Funder'] + '_' + df_SEgrants['Funder reference'] 

grantset_concat = set(df_SEgrants['concat'])


#FILTER OFF GRANTS ROWS NOT IN SE (BY FUNDER + FUNDER REF)
df_1['concat'] = df_1['Funder'] + '_' + df_1['Award Reference']
df_2 = df_1.loc[df_1['concat'].isin(grantset_concat)]

print('RF grants-pub links (pubs and grants in SE): ', len(df_2.index))

# df_2.to_csv('output/grantsinSE.csv',  header=True)



#LOOKUP GRANTID (FROM SE GRANTS)

print('\n')
print('#Lookup grantID')
print('---------------------------------------')

df_SEgrants = df_SEgrants.rename(columns={'ID': 'Grant_ID'})

print(df_SEgrants.head())
# df_SEgrants.to_csv('output/DFSEgrants.csv',  header=True)
df_3 = pd.merge(df_SEgrants[['Funder reference', 'Grant_ID', 'Proprietary ID']], df_2, left_on='Funder reference', right_on='Award Reference', how ='inner')
# df_3.to_csv('output/addedgrantID.csv',  header=True)

print('Added grant ID count: ', len(df_3.index))



#LOOKUP PUBID (FROM SE PUBS)
print('\n')
print('#Lookup PubID')
print('---------------------------------------')

df_pubs = df_pubs.rename(columns={'ID': 'Pub_ID'})
# df_pubs.to_csv ('output/dfpubs.csv')

df_4 = pd.merge(df_pubs[['DOI', 'Pub_ID']], df_3, left_on='DOI', right_on='DOI', how ='inner')
# df_4 = df_4.loc[df_4['Pub_ID']=='94566']
# breakpoint()

# df_4['Pub_ID'] = df_4['Pub_ID'].astype(str)
# df_4['Grant_ID'] = df_4['Grant_ID'].astype(str)
df_4['Link'] = df_4['Grant_ID'] + '_' + df_4['Pub_ID']

print('Add DOI count: ', len(df_4.index))
df_4 = df_4.drop_duplicates(['Link'], keep='first')
# df_4.to_csv('linkstest.csv', index=False)
# df_4.to_csv('output/addedDOI.csv',  header=True)
print('Dedup Add DOI count: ', len(df_4.index))
#OPEN SE GRANT_PUB LINKS
# breakpoint()
# df_links = pd.read_csv('../input/se_objrels_api.csv', encoding='utf-8-sig',dtype=str)
df_links = pd.read_csv('../input/grantpubrels_sql.csv',dtype=str)

# Rename to test with SQL gathered grant pub links
df_links = df_links.rename(columns={'Grant ID': 'Object ID (source)'})
df_links = df_links.rename(columns={'Publication ID': 'Object ID (target)'})
#df_links = pd.read_csv('../input/se_grants_obj_links.csv', encoding='latin-1',parse_dates=True)

df_links['Object ID (source)'] = df_links['Object ID (source)'].astype(str)
df_links['Object ID (target)'] = df_links['Object ID (target)'].astype(str)
print('converted to string')

df_links['Link'] = df_links['Object ID (source)'] + '_' + df_links['Object ID (target)']
# df_links.to_csv('output/df_links2.csv',  header=True)
#FILTER OFF EXISTING GRANT PUB LINKS
print('No of links in grant obj links SE report:', len(df_links.index))
print('\n')
print('#Open Grant Pub links anfd filter off existing')
print('---------------------------------------')



df_5 = pd.merge(df_4, df_links[['Object ID (source)', 'Object ID (target)', 'Link']],on='Link', how='outer', indicator=True)
# df_5.to_csv('relstest.csv',index=False)
df_6 = df_5.loc[df_5['_merge']=='left_only']
df_7 = df_5.loc[df_5['_merge']=='both']

df_6 = df_6[['DOI', 'Pub_ID', 'Funder reference', 'Grant_ID', 'Proprietary ID']]


df_7['Object ID (source)'] = df_7['Object ID (source)'].astype(int)
df_7['Object ID (target)'] = df_7['Object ID (target)'].astype(int)
#WRITE FILES
# df_7.to_csv('output/linkexists.csv',  header=True)
df_6.to_csv('output/importpublinks.csv',  header=True)

print('Number of links existing :  ',len(df_7.index))
print('Number of links to import (not existing):  ',len(df_6.index))

#22/01/18 Ln 14 changed 'Digital ID' to 'DOI'