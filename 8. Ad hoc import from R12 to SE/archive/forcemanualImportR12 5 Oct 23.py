import sys
import pandas as pd
import numpy as np

#IMPORT USING 1_Grants to SE - R12 API Importer

#IMPORT OUTPUT FILE VIA R12 TO SE IMPORTER

#print('Before running, make sure you set the flag to be entered in the RFID field')

# CHANGE LOG
# 15/02/2021 Will create an import file whether or not it is in Se already i.e. when an ovewrite is required

oracleid = input('Enter Oracle Project ID of grant to import: ')
oracleid = int(oracleid)
oracleid = [oracleid]


# GET DATA FILES
df_R12t = pd.read_csv('../input/r12_grants.csv', encoding='utf-8', parse_dates=True)

print(df_R12t['Oracle Project ID'].dtype)

df_R12t = df_R12t.loc[df_R12t['Oracle Project ID'].isin(oracleid)]



df_R12t = df_R12t.rename(columns={'Project Name': 'R12AwardTitle','Project Number':'Oracle Reference'})


# FORMAT DATES

df_R12t['Announced End Date'] = pd.to_datetime(df_R12t['Announced End Date'], dayfirst=True)


# REMOVE ALL TEXT AFTER # FOR 'R12 PROJECT CUSTOMER' (FUNDER REF)
df_R12t['Customer Order Number'] = df_R12t['Customer Order Number'].str.split('#').str[0]
df_R12t['Customer Order Number'] = df_R12t['Customer Order Number'].str.strip()
df_R12t['Customer Order Number'] = df_R12t['Customer Order Number'].replace(['0'], '')

#REMOVE / AMD ALL TEXT AFTER FOR MRC WHERE REF STARTS WITH G. FOR WHERE WE IMPORT OXFORD NOT LEAD GRANTS FORM RF FUNDERS

# df_R12t['Customer Order Number'] = np.where((df_R12t['Project Customer'] == 'Medical Research Council') & (df_R12t['Customer Order Number'].str[0] == 'G'), df_R12t['Customer Order Number'].str.rsplit('/',1).str[0],df_R12t['Customer Order Number'])
# df_R12t['Customer Order Number'] = np.where((df_R12t['Project Customer'] == 'Medical Research Council') & (df_R12t['Customer Order Number'].str[0] == 'G'), df_R12t['Customer Order Number'].str.rsplit('-',1).str[0],df_R12t['Customer Order Number'])
# df_R12t['Customer Order Number'] = np.where((df_R12t['Project Customer'] == 'Medical Research Council') & (df_R12t['Customer Order Number'].str[0] == 'G'), df_R12t['Customer Order Number'].str.rsplit(' ',1).str[0],df_R12t['Customer Order Number'])
# df_R12t['Customer Order Number'] = df_R12t['Customer Order Number'].str.strip()


#JUST IN CASE IT IS A RF FUNDER - UPDATE FUNDER NAMES IN R12 TO MATCH RESEARCHFISH
df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Academy of Medical Sciences (AMS)'], 'Academy of Medical Sciences')
df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Biotechnology and Biological Sciences Research Council'], 'Biotechnology & Biological Sciences Research Council')
df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Economic and Social Research Council'], 'Economic & Social Research Council')
df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Engineering and Physical Sciences Research Council'], 'Engineering & Physical Sciences Research Council')
df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Natural Environmental Research Council'], 'Natural Environment Research Council')
df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Novo Nordisk Fonden'], 'Novo Nordisk UK Research Foundation')
df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['The British Council'], 'British Council')
df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['The Cure Parkinsons Trust'], 'Cure Parkinson\'s Trust')
df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['National Centre for the Replacement, Refinement and Reduction of Animals in Research (NC3Rs)'], 'National Centre for the Replacement, Refinement and Reduction of Animals in research (NC3RS)')


# FILTER R12 DATA AND PRINT R12 COUNTS Pt.2
df_R12 = df_R12t.drop_duplicates(['Customer Order Number'], keep='first')

print(df_R12)

df_grantImportFile = df_R12
df_grantImportFile.loc[:,'Resfish funder']='N'
df_grantImportFile.loc[:,'Data source']='R12'
df_grantImportFile.loc[:,'Researchfish ID']='M'
df_grantImportFile.loc[:,'Blank']=''


df_grantImportFile = df_grantImportFile[
    ['Oracle Project ID','Researchfish ID','Customer Order Number', 'R12AwardTitle', 'Project Customer','Project Type', 'Blank', 'Oracle Reference', 'Project Status', 'Blank', 'Project Funding Type','Resfish funder','Data source','Project Start Date',
     'Announced End Date','Blank','Blank']]



df_grantImportFile['Project Start Date'] = pd.to_datetime(df_grantImportFile['Project Start Date'])
df_grantImportFile['StartYear'], df_grantImportFile['StartMonth'], df_grantImportFile['StartDay'] = df_grantImportFile[
                                                                                                        'Project Start Date'].dt.year, \
                                                                                                    df_grantImportFile[
                                                                                                        'Project Start Date'].dt.month, \
                                                                                                    df_grantImportFile[
                                                                                                        'Project Start Date'].dt.day

df_grantImportFile['Announced End Date'] = pd.to_datetime(df_grantImportFile['Announced End Date'])
df_grantImportFile['EndYear'], df_grantImportFile['EndMonth'], df_grantImportFile['EndDay'] = df_grantImportFile[
                                                                                                  'Announced End Date'].dt.year, \
                                                                                              df_grantImportFile[
                                                                                                  'Announced End Date'].dt.month, \
                                                                                              df_grantImportFile[
                                                                                                  'Announced End Date'].dt.day


df_grantImportFile.to_csv('output/grantimport.csv', header=True)

print('Written')
# 29/11/2017 Removed Ln93 filter off students as field not if RF grants. Unsure why this worked last time - did RF remove column?
