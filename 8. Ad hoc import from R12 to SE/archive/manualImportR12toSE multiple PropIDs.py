import sys
import pandas as pd



mode = input('How do you wish to select Pub ID? Enter 1 to enter ID manually or Enter 2 to load from a csv file: ')
if mode == '1':
    propid = input('Enter Oracle Project ID of grant to import: ')
    propidset = {propid}

elif mode == '2':
    df = pd.read_csv('input/propids.csv', encoding='Latin-1')
    df['ID'] = df['ID'].astype(str)
# print(df)
    propidset = set(df['ID'])
    print('There are ', len(propidset), 'grants to import')



# GET DATA FILES
df_R12t = pd.read_csv('../../input/r12_grants.csv', encoding='latin-1', parse_dates=True, dtype={'Oracle Project ID': str})
df_R12t = df_R12t.loc[df_R12t['Oracle Project ID'].isin(propidset)]

df_R12t = df_R12t.rename(columns={'Project Name': 'R12AwardTitle'})

# FORMAT DATES

df_R12t['Project End Date'] = pd.to_datetime(df_R12t['Project End Date'], dayfirst=True)


# REMOVE ALL TEXT AFTER # FOR 'R12 PROJECT CUSTOMER' (FUNDER REF)
df_R12t['Customer Order Number'] = df_R12t['Customer Order Number'].str.split('#').str[0]
df_R12t['Customer Order Number'] = df_R12t['Customer Order Number'].str.strip()
df_R12t['Customer Order Number'] = df_R12t['Customer Order Number'].replace(['0'], '')


#JUST IN CASE IT IS A RF FUNDER - UPDATE FUNDER NAMES IN R12 TO MATCH RESEARCHFISH
df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Academy of Medical Sciences'], 'Academy of Medical Sciences (AMS)')
df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Biotechnology & Biological Sciences Research Council'], 'Biotechnology and Biological Sciences Research Council')
df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Economic & Social Research Council'], 'Economic and Social Research Council')
df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Engineering & Physical Sciences Research Council'], 'Engineering and Physical Sciences Research Council')
df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Natural Environmental Research Council'], 'Natural Environment Research Council')
df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Novo Nordisk UK Research Foundation'], 'Novo Nordisk Fonden')
df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['British Council'], 'The British Council')
df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Cure Parkinson\'s Trust'], 'The Cure Parkinsons Trust')
df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['National Centre for the Replacement, Refinement and Reduction of Animals in research (NC3RS)'], 'National Centre for the Replacement, Refinement and Reduction of Animals in Research (NC3Rs)')


# FILTER R12 DATA AND PRINT R12 COUNTS Pt.2
df_R12 = df_R12t.drop_duplicates(['Customer Order Number'], keep='first')



print('\n')
print('#Open SE grants')
print('---------------------------------------')

df_SEgrants = pd.read_csv('../../input/se_grants_api.csv')

grants_se = df_SEgrants['Funder reference'].tolist()

dfSet = set(grants_se)

print('Items in SE Grants dedup', len(dfSet))

df_grantImportFile = df_R12.loc[df_R12['Customer Order Number'].isin(grants_se) == False]
print('Number of grants to import:  ', df_grantImportFile['Customer Order Number'].count())
df_grantexists = df_R12.loc[df_R12['Customer Order Number'].isin(grants_se) == True]
print('Number of grants already exist:  ', df_grantexists['Customer Order Number'].count())

df_grantImportFile.to_csv('output/grantimportfileallfields.csv', header=True)
# df_grantImportFile = df_grantImportFile[['Oracle Project ID','Customer Order Number', 'ID','RFAwardTitle','Project Customer','Project Funding Type','Project Type','Project Start Date','Project End Date']]


df_grantImportFile.to_csv('output/grantimportpre.csv', header=True)
df_grantexists = df_grantexists[
    ['Oracle Project ID', 'Customer Order Number', 'R12AwardTitle', 'Project Type', 'Project Start Date',
     'Project End Date', 'Project Status', 'Project Customer', 'Project Funding Type']]
df_grantexists.to_csv('output/grantexists.csv', header=True)

df_grantImportFile['Resfish funder']='N'
df_grantImportFile['Data source']='R12'
df_grantImportFile['Researchfish ID']='M'
df_grantImportFile['Blank']=''


df_grantImportFile = df_grantImportFile[
    ['Oracle Project ID','Researchfish ID','Customer Order Number', 'R12AwardTitle', 'Project Customer','Project Type', 'Blank', 'Oracle Project ID', 'Project Status', 'Blank', 'Project Funding Type','Resfish funder','Data source','Project Start Date',
     'Project End Date','Blank','Blank']]



df_grantImportFile['Project Start Date'] = pd.to_datetime(df_grantImportFile['Project Start Date'])
df_grantImportFile['StartYear'], df_grantImportFile['StartMonth'], df_grantImportFile['StartDay'] = df_grantImportFile[
                                                                                                        'Project Start Date'].dt.year, \
                                                                                                    df_grantImportFile[
                                                                                                        'Project Start Date'].dt.month, \
                                                                                                    df_grantImportFile[
                                                                                                        'Project Start Date'].dt.day

df_grantImportFile['Project End Date'] = pd.to_datetime(df_grantImportFile['Project End Date'])
df_grantImportFile['EndYear'], df_grantImportFile['EndMonth'], df_grantImportFile['EndDay'] = df_grantImportFile[
                                                                                                  'Project End Date'].dt.year, \
                                                                                              df_grantImportFile[
                                                                                                  'Project End Date'].dt.month, \
                                                                                              df_grantImportFile[
                                                                                                  'Project End Date'].dt.day
df_grantImportFile['Researchfish ID']='M'


df_grantImportFile.to_csv('output/grantimport.csv', header=True)


# 29/11/2017 Removed Ln93 filter off students as field not if RF grants. Unsure why this worked last time - did RF remove column?
