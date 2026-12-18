import sys
import pandas as pd
import numpy as np

#IMPORT USING 1_Grants - R12 API Importer

#IMPORT OUTPUT FILE VIA R12 TO SE IMPORTER

# CHANGE LOG
# 23/05/24: Add check for PropID against all inst sources, and not just highest precedence, otherwise will miss PropID where DImensions record
# 06/10/23: 
# - Removed write of ResFish funder and REsearchfish ID
# - Compared with existing grants using ORacle Project ID/PropID instead of Oracle reference
# 05/10/23: 
# - Always writes to import file but gives warning (i.e. no need for additional 'Force import' script)
# - Added funder dict, and looked up existing against Oracle Reference instead of funder reference
# 15/02/2021 
# Updated to use 'Announced End Date' insead of 'Project End date' to write to output file.

funderdict_dim = {
# normalize R12 names to Dimensions name
'Alzheimer\'s Research UK':'Alzheimer’s Research UK',
'Biotechnology & Biological Sciences Research Council':'Biotechnology and Biological Sciences Research Council',
'Biotechnology & Biological Sciences Research Counc':'Biotechnology and Biological Sciences Research Council',
'Economic & Social Research Council':'Economic and Social Research Council',
'Engineering & Physical Sciences Research Council':'Engineering and Physical Sciences Research Council',
'Guts UK Charity':'Guts UK',
'Human Frontier Science Program Organization':'International Human Frontier Science Program Organization',
'James S McDonnell Foundation':'James S. McDonnell Foundation',
'National Centre for the Replacement, Refinement and Reduction of Animals in research (NC3RS)':'National Centre for the Replacement Refinement and Reduction of Animals in Research',
'Natural Environmental Research Council':'Natural Environment Research Council',
'NIHR':'National Institute for Health and Care Research',
'Volkswagen-Stiftung':'Volkswagen Foundation'
}

        
def tidyfunder_dim(funder_name):
	for key in funderdict_dim:
		if key.lower() == funder_name.lower():
			funder_name = funderdict_dim[key]
	return funder_name


funderdict_rf = {
# preemptively normalize R12 names (not in Dimensions) to ResFish names

'Dunhill Medical Trust':'The Dunhill Medical Trust',
'European Foundation for the  Study of Diabetes':'European Foundation for the Study of Diabetes',
'Mq: Transforming Mental Health':'MQ: Transforming Mental Health',
'Lundbeck Foundation (Lundbeckfonden)':'Lundbeck Foundation',
'North Bristol NHS Trust':'North Bristol NHS Trust - Funder',
'Novo Nordisk UK Research Foundation':'Novo Nordisk Fonden',
'Brain Tumour Charity':'The Brain Tumour Charity',
'British Council':'The British Council',
'Cure Parkinson\'s Trust':'The Cure Parkinsons Trust',

# Dimensions funder names where no conflict between R12 and Dimensions, but conflict between Dimensions and ResFish, 
# so keep as per Dimensions but will require further normalization for ResFish export
# 'Academy of Medical Sciences':'Academy of Medical Sciences (AMS)',
# 'Alzheimer\'s Research UK':'Alzheimers Research UK',
# 'National Centre for the Replacement, Refinement and Reduction of Animals in research (NC3RS)':'National Centre for the Replacement, Refinement and Reduction of Animals in Research (NC3Rs)',
}


def tidyfunder_rf(funder_name):
	for key in funderdict_rf:
		if key.lower() == funder_name.lower():
			funder_name = funderdict_rf[key]
	return funder_name

# LIST OF CRUK GRANTS IMPORTED DIRECT FROM RF SO WILL CREATE DUPOLICATES IF NOT EXLUDED
cruk_exclude = ['1445137','6623','76120','249126','2773','1012131','6038','1909140','108118','1262131','1491132','4473','1821140','2353','233122','658127','1101132','1098131','3452','4127','74112','833133','6243','386129','894134','3312','657128','2572','323120','898131','4530','4757','657131','203121','2951','194121','933132','423136','4613','200120','634127','1788140','4257','933131','3654','6361','270120','183120','28078','43085','3170','425140','1928142','2742','5695','718131','1750139','1411133','3732','328127','1150132','3584','1825142','106120','2702','134121','244125','398132','2262','202120','2466','5173','1400135','4659','1271132','300121']


oracleid = input('Enter Oracle Project ID of grant to import: ')
oracleid = str(oracleid)
oracleid = [oracleid]

# GET DATA FILES
df_R12t = pd.read_csv('../input/r12_grants.csv', encoding='utf-8-sig', parse_dates=True)



df_R12t['Oracle Project ID'] = df_R12t['Oracle Project ID'].astype('string')

df_R12t = df_R12t.loc[df_R12t['Oracle Project ID'].isin(oracleid)]


df_R12t = df_R12t.rename(columns={'Project Name': 'R12AwardTitle','Project Number':'Oracle Reference'})


# FORMAT DATES

df_R12t['Announced End Date'] = pd.to_datetime(df_R12t['Announced End Date'], dayfirst=True)


# REMOVE ALL TEXT AFTER # FOR 'R12 PROJECT CUSTOMER' (FUNDER REF)
df_R12t['Customer Order Number'] = df_R12t['Customer Order Number'].str.split('#').str[0]
df_R12t['Customer Order Number'] = df_R12t['Customer Order Number'].str.strip()
df_R12t['Oracle Project ID'] = df_R12t['Oracle Project ID'].astype('string')
df_R12t['Oracle Project ID'] = df_R12t['Oracle Project ID'].str.strip()
# df_R12t['Customer Order Number'] = df_R12t['Customer Order Number'].replace(['0'], '')

#CLEAN MRC REFERENCES (REMOVE /* WHERE REF IS G*)
# 
# df_R12t['Customer Order Number'] = np.where((df_R12t['Project Customer'] == 'Medical Research Council') & (df_R12t['Customer Order Number'].str[0] == 'G'), df_R12t['Customer Order Number'].str.split('/')[0],df_R12t['Customer Order Number'])
# df_R12t['Customer Order Number'] = np.where((df_R12t['Project Customer'] == 'Medical Research Council') & (df_R12t['Customer Order Number'].str[0] == 'G'), df_R12t['Customer Order Number'].str.split('-')[0],df_R12t['Customer Order Number'])
# df_R12t['Customer Order Number'] = np.where((df_R12t['Project Customer'] == 'Medical Research Council') & (df_R12t['Customer Order Number'].str[0] == 'G'), df_R12t['Customer Order Number'].str.split(' ')[0],df_R12t['Customer Order Number'])
# df_R12t['Customer Order Number'] = df_R12t['Customer Order Number'].str.strip()
# 
# 
# 
# #CLEAN CRUK REFERENCES (USE STRING AGTER /A)
# df_R12t['Customer Order Number'] = np.where((df_R12t['Project Customer'] == 'Cancer Research UK') & (df_R12t['Customer Order Number'].str.contains('/A')), df_R12t['Customer Order Number'].split('/A')[1],df_R12t['Customer Order Number'])

# UDATE FOR DIMENSIONS MATCHING

df_R12t['Project Customer'] = df_R12t['Project Customer'].apply(tidyfunder_dim)


# UDATE FOR RF MATCHING

df_R12t['Project Customer'] = df_R12t['Project Customer'].apply(tidyfunder_rf)

# FILTER R12 DATA AND PRINT R12 COUNTS Pt.2
df_R12 = df_R12t.drop_duplicates(['Oracle Project ID'], keep='first')



#GET SET OF EXISTING GRANTS
df_SEgrants = pd.read_csv('../input/se_grants_inst_sql.csv',dtype={'Proprietary ID': str})
# df_SEgrants['Proprietary ID'] = df_SEgrants['Proprietary ID'].astype(str)
df_SEgrants['Proprietary ID'] = df_SEgrants['Proprietary ID'].str.strip()
se_inst_propid_set = set(df_SEgrants['Proprietary ID'])


df_grantImportFile = df_R12





df_grantImportFile = df_grantImportFile.loc[df_grantImportFile['Oracle Project ID'].isin(cruk_exclude)==False]

print('Number of grants to import:  ', len(df_grantImportFile.index))

df_test_existing = df_R12.loc[df_R12['Oracle Project ID'].isin(se_inst_propid_set) == False]

if len(df_test_existing) > 0:
    print('OK to import - this grant (Oracle refefence) does not exisit in Elements')
else:
    print('*** Warning! This grant (Oracle refefence) already exists in Elements ***')
    print('*** Importing will overwrite existing data ***')
    print('*** Please compare with existing data in Elements prior to importing ***')

# df_grantImportFile['Resfish funder']=''
df_grantImportFile['Data source']='M'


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


df_grantImportFile = df_grantImportFile[[
'Oracle Project ID',
'Customer Order Number',
'R12AwardTitle', 
'Project Customer',
'Oracle Reference',
'Project Start Date',
'Announced End Date',
'StartDay',
'StartMonth',
'StartYear',
'EndDay',
'EndMonth',
'EndYear',

]]

df_grantImportFile.to_csv('output/grantimport.csv',  index = False, header=True, encoding = 'utf-8-sig')
	
print('File written')

# 29/11/2017 Removed Ln93 filter off students as field not if RF grants. Unsure why this worked last time -