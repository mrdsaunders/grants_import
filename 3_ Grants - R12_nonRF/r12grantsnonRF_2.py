
import pandas as pd


# Written by    David Saunders
# Created
# Last updated   30-11-2018 to also import where funder is RF funder but Oxford not lead (Customer Relationship is Non-Paying)
# Description:
# Produces a list of R12 grants to import where funder is not a RF funder OR funder is an RF  funder but Oxford not lead (Customer relationship = Non-Paying). See grants user guide for details.
#Note code in Ln 41 to convert funder name in R12 to the vesion used in Researchfish. 
#Those requiring amending were identified by a vlookup of RF funder name strings against R12 funder name strings and double checking those that weren't found in R12

# CHANGELOG
# 13/11/23: CHanges output format to match others


import time
import numpy as np
start_time = time.time()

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


# def tidyfunder_dim(funder):
#     if funder:
#         for key in funderdict_dim:
#             if key == funder:
#                 funder = funderdict_dim[key]
#         return funder
        
def tidyfunder_dim(funder_name):
	for key in funderdict_dim:
		if key.lower() == funder_name.lower():
			funder_name = funderdict_dim[key]
	return funder_name


funderdict_rf = {
# preemptively normalize R12 names to ResFish names where not in Dimensions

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


#GET R12 AND RESFISH DATA
df_R12t = pd.read_csv('../input/r12_grants.csv', encoding='utf-8',parse_dates=True, dtype={'Oracle Project ID': 'str'})
df_R12t = df_R12t.dropna(subset=['Project Customer'])
df_R12t['Oracle Project ID'] = df_R12t['Oracle Project ID'].str.strip()
df_RF = pd.read_csv('../input/rf_grants.csv', encoding='utf-8-sig',parse_dates=True)

#RENAME HEADINGS

df_R12t = df_R12t.rename(columns={'Project Name': 'R12AwardTitle','Project Number':'Oracle Reference'})

#FORMAT DATES

# df_R12t['Announced End Date'] = pd.to_datetime(df_R12t['Announced End Date'],dayfirst=True)

#REMOVE ALL TEXT AFTER # FOR 'R12 PROJECT CUSTOMER' (FUNDER REF)
df_R12t['Customer Order Number'] = df_R12t['Customer Order Number'].str.split('#').str[0]
df_R12t['Customer Order Number'] = df_R12t['Customer Order Number'].str.strip()
# df_R12t['Customer Order Number'] = df_R12t['Customer Order Number'].replace(['0'], '')


# UDATE FOR DIMENSIONS MATCHING

df_R12t['Project Customer'] = df_R12t['Project Customer'].apply(tidyfunder_dim)


# UDATE FOR RF MATCHING

df_R12t['Project Customer'] = df_R12t['Project Customer'].apply(tidyfunder_rf)



#GET LIST OF RF FUNDERS

#USE FUNDERS FROM RF MEMBER LIST
df_funders = pd.read_csv('../input/rf_funders.csv', encoding='latin-1')
rf_funders = set(df_funders['funder'])
print('Number of RF funders: ', len(rf_funders))

# #UPDATE R12 FUNDER NAMES TO MATCH RESEARCHFISH (See header for details)
# df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Academy of Medical Sciences'], 'Academy of Medical Sciences (AMS)')
# df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Alzheimer\'s Research UK'], 'Alzheimers Research UK')
# df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Biotechnology & Biological Sciences Research Counc'], 'Biotechnology and Biological Sciences Research Council')
# df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Biotechnology & Biological Sciences Research Council'], 'Biotechnology and Biological Sciences Research Council')
# df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Dunhill Medical Trust'], 'The Dunhill Medical Trust')
# df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Economic & Social Research Council'], 'Economic and Social Research Council')
# df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Engineering & Physical Sciences Research Council'], 'Engineering and Physical Sciences Research Council')
# df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['European Foundation for the  Study of Diabetes'], 'European Foundation for the Study of Diabetes')
# #corrected in R12 but leave anyway:
# df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Natural Environmental Research Council'], 'Natural Environment Research Council')
# df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Mq: Transforming Mental Health'], 'MQ: Transforming Mental Health')
# df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Lundbeck Foundation (Lundbeckfonden)'], 'Lundbeck Foundation')
# df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['North Bristol NHS Trust'], 'North Bristol NHS Trust - Funder')
# df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Novo Nordisk UK Research Foundation'], 'Novo Nordisk Fonden')
# df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Brain Tumour Charity'], 'The Brain Tumour Charity')
# df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['British Council'], 'The British Council')
# #No longer in luist of REf funder but keep in anyway:
# df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['Cure Parkinson\'s Trust'], 'The Cure Parkinsons Trust')
# 
# #Only formatting but do anyway:
# df_R12t['Project Customer'] = df_R12t['Project Customer'].replace(['National Centre for the Replacement, Refinement and Reduction of Animals in research (NC3RS)'], 'National Centre for the Replacement, Refinement and Reduction of Animals in Research (NC3Rs)')
print('\n')
print('#Process R12')
print('---------------------------------------')

print('Number of grant rows pre seelction: ', len(df_R12t))

#SELECT GRANTS TO IMPORT

df_R12t = df_R12t.loc[(df_R12t['Project Customer'].isin(rf_funders)==False)  | (df_R12t['Project Customer'].isin(rf_funders)) & (df_R12t['Customer Relationship']=='Non-Paying (Primary)')]

##New code

#df_R12t['Flag'] = np.where((df_R12t['Project Customer'].isin(rf_funders)) & (df_R12t['Customer relationship']=='Non-Paying (Primary)'),"NL","")


#SELECT FUNDER CATEGORIES

df_R12t = df_R12t.loc[((df_R12t['Project Customer'] == "European Commission") & (df_R12t['Project Funding Type'] == "EU Government")) | ((df_R12t['Project Funding Type'] == "Research Councils") | (df_R12t['Project Funding Type'] == "UK Charity (QR)") | (df_R12t['Project Funding Type'] == "EU Charity (QR)")|(df_R12t['Project Funding Type'] == "Non-EU Charity (QR)")| (df_R12t['Project Funding Type'] == "UK Charity (no QR)"))]

print('Number of grant rows post selection (non RF or RF and Ox not lead): ', len(df_R12t))


#DROP DUPLICATES
df_R12 = df_R12t.drop_duplicates(['Oracle Project ID'], keep='first')
print('Deduplicate: ', len(df_R12))

#DROP STUDENTSHIPS
df_R12 = df_R12.loc[df_R12['Studentship'] != 'Yes']
print('Drop studentships: ', len(df_R12))


#GET SET OF EXISTING GRANTS
df_SEgrants = pd.read_csv('../input/se_grants_inst_sql.csv',dtype={'Proprietary ID': str})
df_SEgrants['Proprietary ID'] = df_SEgrants['Proprietary ID'].astype(str)
df_SEgrants['Proprietary ID'] = df_SEgrants['Proprietary ID'].str.strip()
se_inst_propid_set = set(df_SEgrants['Proprietary ID'])

# COMPARE WITH EXISTING SET
df_grantImportFile = df_R12.loc[df_R12['Oracle Project ID'].isin(se_inst_propid_set)== False]
df_grantExists = df_R12.loc[df_R12['Oracle Project ID'].isin(se_inst_propid_set)== True]

print('Number of grants to import:  ',len(df_grantImportFile))
print('Number of grants exist PropID:  ',len(df_grantExists))




# #GET SET OF GRANTS
# df_SEgrants = pd.read_csv('../input/se_grants_sql.csv',dtype={'Proprietary ID': object}) #dtype=str
# 
# grants_se = set(df_SEgrants['Proprietary ID'].tolist())
# 
# 
# print('\n')
# print('SE Grants', len(grants_se))
# 
# 
# 
# df_grantImportFile = df_R12.loc[df_R12['Oracle Project ID'].isin(grants_se)== False]
# print('Number of grants to import(prop):  ',len(df_grantImportFile))
# df_grantexists = df_R12.loc[df_R12['Oracle Project ID'].isin(grants_se)== True]
# print('Number of grants already exist(prop):  ',len(df_grantexists))

#Add in new fields for RF funders
#df_grantImportFile['Resfish funder']='N'
# df_grantImportFile['Data source']='R12-nonRF'




df_grantImportFile['Project Start Date'] = pd.to_datetime(df_grantImportFile['Project Start Date'])
df_grantImportFile['StartYear'], df_grantImportFile['StartMonth'], df_grantImportFile['StartDay'] = df_grantImportFile['Project Start Date'].dt.year, df_grantImportFile['Project Start Date'].dt.month, df_grantImportFile['Project Start Date'].dt.day

df_grantImportFile['Announced End Date'] = pd.to_datetime(df_grantImportFile['Announced End Date'])
df_grantImportFile['EndYear'], df_grantImportFile['EndMonth'], df_grantImportFile['EndDay'] = df_grantImportFile['Announced End Date'].dt.year, df_grantImportFile['Announced End Date'].dt.month, df_grantImportFile['Announced End Date'].dt.day

##New code

# df_grantImportFile['Flag'] = np.where((df_grantImportFile['Project Customer'].isin(rf_funders)) & (df_grantImportFile['Customer Relationship']=='Non-Paying (Primary)'),"NL","")



df_grantImportFile = df_grantImportFile[[
'Oracle Project ID',
'Customer Order Number',
# 'RFAwardTitle', 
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


df_grantImportFile.to_csv('output/grantimport.csv', index = False, header=True)
	

#29/11/2017 Removed Ln93 filter off students as field not if RF grants. Unsure why this worked last time - did RF remove column?
#12/04/18 Change stuidentship from ==No to != Yes Ln67
#12/04/18 Removed line to remove blank funder refs or Oracle Project No Ln71-75
