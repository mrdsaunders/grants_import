# CHANGELOG
# 23/10/24: Add check for PropID against all inst sources, and not just highest precedence, otherwise will miss PropID where DImensions record

import pandas as pd

excluded = []


#GET R12 AND RESFISH DATA
df_R12t = pd.read_csv('../input/r12_grants_internal.csv', encoding='utf-8',parse_dates=True, dtype={'Oracle Project ID': str,'Customer Order Number': str, 'Studentship':str})
df_R12t['Oracle Project ID'] = df_R12t['Oracle Project ID'].str.strip()
#df_RF = pd.read_csv('../input/rf_grants.csv', encoding='latin-1',parse_dates=True)

#RENAME HEADINGS

df_R12t = df_R12t.rename(columns={'Project Name': 'R12AwardTitle','Project Number':'Oracle Reference'})

#FORMAT DATES

df_R12t['Project End Date'] = pd.to_datetime(df_R12t['Project End Date'],dayfirst=True)

#REMOVE ALL TEXT AFTER # FOR 'R12 PROJECT CUSTOMER' (FUNDER REF)
df_R12t['Customer Order Number'] = df_R12t['Customer Order Number'].str.split('#').str[0]
df_R12t['Customer Order Number'] = df_R12t['Customer Order Number'].str.strip()
df_R12t['Customer Order Number'] = df_R12t['Customer Order Number'].replace(['0'], '')





#UPDATE FUNDER NAMES IN R12 TO MATCH RESEARCHFISH
#df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Academy of Medical Sciences'], 'Academy of Medical Sciences (AMS)')


print('\n')
print('#Process R12')
print('---------------------------------------')

print('Number of grant rows pre seelction: ', len(df_R12t))
#SELECT FUNDER CATEGORIES

# df_R12t = df_R12t.loc[(df_R12t['Project Customer'] == 'John Fell Fund') & (df_R12t['Project Type'] == 'John Fell Fund') ]
df_R12t = df_R12t.loc[

df_R12t['Project Customer'].isin(('John Fell Fund', 'Strategic Innovation Fund','Strategic Research Fund'))
&
(df_R12t['Oracle Reference'] not in excluded)

]


df_R12t = df_R12t.loc[(df_R12t['R12AwardTitle'].str.contains('DO NOT USE') == False)]


print('Number of grant rows post selection: ', len(df_R12t))

#PRINT R12 COUNTS Pt.1
# print ('R12 counts:')
# print ('---------------------------------------')
# print('R12 task records: ', len(df_R12t.index))
# df_R12t = df_R12t.dropna(subset=['Customer Order Number'])
# print('R12 rows remove blank refs: ', len(df_R12t.index))
# print('R12 rows remove blank refs count refs: ', df_R12t['Customer Order Number'].count())

#DROP DUPLICATES
df_R12 = df_R12t.drop_duplicates(['Oracle Project ID'], keep='first')
print('Deduplicate: ', df_R12['Oracle Project ID'].count())

#DROP STUDENTSHIPS
df_R12 = df_R12.loc[df_R12['Studentship'] != 'Yes']
print('Drop studentships: ', df_R12['Oracle Project ID'].count())


#GET SET OF EXISTING GRANTS
df_SEgrants = pd.read_csv('../input/se_grants_inst_sql.csv',dtype={'Proprietary ID': str})
df_SEgrants['Proprietary ID'] = df_SEgrants['Proprietary ID'].str.strip()
se_inst_propid_set = set(df_SEgrants['Proprietary ID'])


# COMPARE WITH EXISTING SET
df_grantImportFile = df_R12.loc[df_R12['Oracle Project ID'].isin(se_inst_propid_set)== False]
df_grantExists = df_R12.loc[df_R12['Oracle Project ID'].isin(se_inst_propid_set)== True]

print('Number of grants to import:  ',len(df_grantImportFile))
print('Number of grants exist PropID:  ',len(df_grantExists))




# # df_R12.to_csv('output/df_R12Filtered.csv',  header=True)
# 
# #GET SET OF GRANTS
# df_SEgrants = pd.read_csv('../input/se_grants_sql.csv',dtype={'Proprietary ID': str})
# grants_se = df_SEgrants['Proprietary ID'].tolist()
# dfSet = set(grants_se)
# 
# #print('Length of df list prop:', len(grants_se))
# print('Length of df set prop:', len(dfSet))
# 
# #grants_se_ref = df_SEgrants['Funder reference'].tolist()
# #dfSet_ref = set(grants_se_ref)
# 
# #print('Length of df list ref:', len(grants_se_ref))
# #print('Length of df set ref:', len(dfSet_ref))
# 
# 
# 
# df_grantImportFile = df_R12.loc[df_R12['Oracle Project ID'].isin(dfSet)== False]
# print('Number of grants to import(prop):  ',len(df_grantImportFile.index))
# df_grantexists = df_R12.loc[df_R12['Oracle Project ID'].isin(dfSet)== True]
# print('Number of grants already exist(prop):  ',len(df_grantexists.index))

#add in for test

# df_grantImportFile2 = df_R12.loc[df_R12['Customer Order Number'].isin(dfSet_ref)== False]
# print('Number of grants to import (ref):  ',len(df_grantImportFile2.index))
# df_grantexists2 = df_R12.loc[df_R12['Customer Order Number'].isin(dfSet_ref)== True]
# print('Number of grants already exist (ref):  ',len(df_grantexists2.index))



# df_grantImportFile['Data source']='R12_internal'


df_grantImportFile['Project Start Date'] = pd.to_datetime(df_grantImportFile['Project Start Date'])
df_grantImportFile['StartYear'], df_grantImportFile['StartMonth'], df_grantImportFile['StartDay'] = df_grantImportFile['Project Start Date'].dt.year, df_grantImportFile['Project Start Date'].dt.month, df_grantImportFile['Project Start Date'].dt.day

df_grantImportFile['Project End Date'] = pd.to_datetime(df_grantImportFile['Project End Date'])
df_grantImportFile['EndYear'], df_grantImportFile['EndMonth'], df_grantImportFile['EndDay'] = df_grantImportFile['Project End Date'].dt.year, df_grantImportFile['Project End Date'].dt.month, df_grantImportFile['Project End Date'].dt.day


df_grantImportFile = df_grantImportFile[[
'Oracle Project ID',
'Customer Order Number',
'R12AwardTitle', 
'Project Customer',
'Oracle Reference', 
'Project Start Date',
'Project End Date',
'StartDay',
'StartMonth',
'StartYear',
'EndDay',
'EndMonth',
'EndYear'
]]


df_grantImportFile.to_csv('output/grantimport.csv', index = False, header=True)
print('File written')