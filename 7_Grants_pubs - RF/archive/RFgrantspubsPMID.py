
import pandas as pd

# Written by    David Saunders 
# Created       
# Last updated  
# Description:
# 
# 
# 
# Further development 1) To match on PMID and not just DOI 2)Only read data non corupted by kilo authored. Not sure whether to do here or in data prep.

#OPEN RF GRANT PUBS

print('\n')
print('#Open RF pubs')
print('---------------------------------------')

df_RF = pd.read_csv('../input/rf_pubs.csv', encoding='latin-1',parse_dates=True)
df_RF = df_RF.rename(columns={'ID': 'RF_ID'})
print('RF publication rows: ', len(df_RF.index))

df_RF1 = df_RF.loc[df_RF['PMID'].notnull()]
print('RF publication rows with PMID (notnull): ', len(df_RF1.index))



#OPEN SE PUBS AND CREATE A SET OF DOIs

print('\n')
print('#Open SE pubs')
print('---------------------------------------')

df_pubs = pd.read_csv('../input/se_pubs.csv',usecols=['ID', 'DOI','Publication type', 'Title', 'PubMedID'], encoding='latin-1',parse_dates=True)
print('Total number of Se pubs:',len(df_pubs))



print('Should be 42926 with PMID')

df_p = df_pubs.loc[df_pubs['PubMedID'].notnull()]
print('Len of df_p loc by PMID' , len(df_p))
publist = df_p['PubMedID'].tolist()
print('publist', len(publist))
pubset = set(df_p['PubMedID'])
print('pubset', len(pubset))


print('Should be 579 with PMId but not DOI')
df_p = df_pubs.loc[(df_pubs['PubMedID'].notnull()) & (df_pubs['DOI'].isnull())]
print('Len of df_p loc by PMID NOT DOI' , len(df_p))
publist = df_p['PubMedID'].tolist()
print('publist not DOI', len(publist))
pubset = set(df_p['PubMedID'])
print('pubset', len(pubset))




#FILTER OFF PUBS ROWS NOT IN SE (BY DOI)
print('\n')
print('#Keep pubs in SE (by PMID)')
print('---------------------------------------')

df_1 = df_RF1.loc[df_RF1['PMID'].isin(pubset)]

print('RF grant-pub links (pubs in SE): ', df_1['PMID'].count())

df_1.to_csv('output/pubsinSE.csv',  header=True)

#FILTER OFF GRANTS ROWS NOT IN SE
#OPEN SE GRANTS AND CREATE SET OF FUNDER REFS

print('\n')
print('#Open SE Grants')
print('---------------------------------------')
df_SEgrants = pd.read_csv('../input/se_grants_api.csv', encoding='latin-1',parse_dates=True)


grantslist = df_SEgrants['Funder reference'].tolist()


print('Compare with existing SE grants:')
print('---------------------------------------')

print('SE Grants list', len(grantslist))

grantset = set(grantslist)

print('SE Grants set', len(grantset))

#FILTER OFF GRANTS ROWS NOT IN SE (BY FUNDER REF)

print('\n')
print('#Filter off grants not in SE')
print('---------------------------------------')


df_2 = df_1.loc[df_1['Award Reference'].isin(grantset)]

print('RF grants-pub links (pubs and grants in SE): ', len(df_2.index))

df_2.to_csv('output/grantsinSE.csv',  header=True)



#LOOKUP GRANTID (FROM SE GRANTS)

print('\n')
print('#Lookup grantID')
print('---------------------------------------')

df_SEgrants = df_SEgrants.rename(columns={'ID': 'Grant_ID'})
df_SEgrants.to_csv('output/DFSEgrants.csv',  header=True)
df_3 = pd.merge(df_SEgrants[['Funder reference', 'Grant_ID', 'Proprietary ID']], df_2, left_on='Funder reference', right_on='Award Reference', how ='inner')
df_3.to_csv('output/addedgrantID.csv',  header=True)

print('Added grant ID count: ', len(df_3.index))


#LOOKUP PUBID (FROM SE PUBS)
print('\n')
print('#Lookup PubID')
print('---------------------------------------')

df_pubs = df_pubs.rename(columns={'ID': 'Pub_ID'})
df_pubs.to_csv ('output/dfpubs.csv')

df_4 = pd.merge(df_pubs[['PubMedID', 'Pub_ID']], df_3, left_on='PubMedID', right_on='PMID', how ='inner')
df_4.to_csv('output/addedDOI.csv',  header=True)

df_4['Pub_ID'] = df_4['Pub_ID'].astype(str)
df_4['Grant_ID'] = df_4['Grant_ID'].astype(str)
df_4['Link'] = df_4['Grant_ID'] + '_' + df_4['Pub_ID']

print('Add DOI count: ', len(df_4.index))
df_4 = df_4.drop_duplicates(['Link'], keep='first')
print('Dedup Add DOI count: ', len(df_4.index))

#OPEN SE GRANT_PUB LINKS

df_links = pd.read_csv('../input/se_objrels_api.csv', encoding='latin-1',parse_dates=True)
df_links.to_csv('output/df_links.csv',  header=True)
# Using Se report rather than API
#df_links = pd.read_csv('../input/se_grants_obj_links.csv', encoding='latin-1',parse_dates=True)

df_links['Object ID (source)'] = df_links['Object ID (source)'].astype(str)
df_links['Object ID (target)'] = df_links['Object ID (target)'].astype(str)
print('covnerted to string')
df_links['Link'] = df_links['Object ID (source)'] + '_' + df_links['Object ID (target)']
df_links.to_csv('output/df_links2.csv',  header=True)
#FILTER OFF EXISTING GRANT PUB LINKS
print('No of links in grant obj links SE report:', len(df_links.index))
print('\n')
print('#Open Grant Pub links anfd filter off existing')
print('---------------------------------------')



df_5 = pd.merge(df_4, df_links[['Object ID (source)', 'Object ID (target)', 'Link']],on='Link', how='outer', indicator=True)

df_6 = df_5.loc[df_5['_merge']=='left_only']
df_7 = df_5.loc[df_5['_merge']=='both']

df_6 = df_6[['DOI', 'Pub_ID', 'Funder reference', 'Grant_ID', 'Proprietary ID']]


df_7['Object ID (source)'] = df_7['Object ID (source)'].astype(int)
df_7['Object ID (target)'] = df_7['Object ID (target)'].astype(int)
#WRITE FILES
df_7.to_csv('output/linkexists.csv',  header=True)
df_6.to_csv('output/importpublinks.csv',  header=True)

print('Number of links existing :  ',len(df_7.index))
print('Number of links to import (not existing):  ',len(df_6.index))

#22/01/18 Ln 14 changed 'Digital ID' to 'DOI'