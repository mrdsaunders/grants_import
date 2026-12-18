
import pandas as pd


# Written by    David Saunders


# CHANGELOG
# 05/06/2026 Update to incude all R12 and not match by RF.
# Notes: Need ot think about how and whether we normalise funder name (suggest 1) no RF don;t need to. 2) Get it right in Oracle 3) UPdate existing back to what is on Oracle. 4) reconsider in light of ResFish replacement
# Also if we are tinkering with funder ref make sure we compasre using Oracle project ID not funder ref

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

df_R12t['Project Start Date'] = pd.to_datetime(
    df_R12t['Project Start Date'],
    dayfirst=True,
    errors='coerce'
)
# 
# 
# print('type',df_R12t['Project Start Date'].dtype)
#RENAME HEADINGS

df_R12t = df_R12t.rename(columns={'Project Name': 'R12AwardTitle','Project Number':'Oracle Reference'})

#FORMAT DATES

# df_R12t['Announced End Date'] = pd.to_datetime(df_R12t['Announced End Date'],dayfirst=True)

# counts from r12:
# Propose - we keep going until we finish with ResFish. Then review - DTP1092 mught have better data in Oracle. 
# mrcg 232
# cruka 1119

#REMOVE ALL TEXT AFTER # FOR 'R12 PROJECT CUSTOMER' (FUNDER REF)
df_R12t['Customer Order Number'] = df_R12t['Customer Order Number'].str.split('#').str[0]
df_R12t['Customer Order Number'] = df_R12t['Customer Order Number'].str.strip()
# df_R12t['Customer Order Number'] = df_R12t['Customer Order Number'].replace(['0'], '')


#CLEAN MRC REFERENCES (REMOVE /* WHERE REF IS G*) (NO LONGER NEEDED)




#CLEAN CRUK REFERENCES (USE STRING AGTER /A)NO LONGER NEEDED 2025 DATA

# UDATE FOR DIMENSIONS MATCHING




# UDATE FOR DIMENSIONS MATCHING

df_R12t['Project Customer'] = df_R12t['Project Customer'].apply(tidyfunder_dim)


# UDATE FOR RF MATCHING

df_R12t['Project Customer'] = df_R12t['Project Customer'].apply(tidyfunder_rf)




print('#Process R12')
print('---------------------------------------')

print('Number of grant rows pre seelction: ', len(df_R12t))


#SELECT FUNDER CATEGORIES

# df_R12t = df_R12t.loc[((df_R12t['Project Customer'] == "European Commission") & (df_R12t['Project Funding Type'] == "EU Government")) | ((df_R12t['Project Funding Type'] == "Research Councils") | (df_R12t['Project Funding Type'] == "UK Charity (QR)") | (df_R12t['Project Funding Type'] == "EU Charity (QR)")|(df_R12t['Project Funding Type'] == "Non-EU Charity (QR)")| (df_R12t['Project Funding Type'] == "UK Charity (no QR)"))]


# ------------

df_R12t = df_R12t.loc[
# ((df_R12t['Project Customer'] == "European Commission") & (df_R12t['Project Funding Type'] == "EU Government")) | 
# NIHR start date after 1 Jan 2026, pending comparison of previously imported ones

# (df_R12t['Project Customer'] == "National Institute for Health Research") & 

(df_R12t['Project Status'] == "Approved") & 
(df_R12t['Project Start Date'] > pd.Timestamp('2026-01-01'))
&
(df_R12t['Project Funding Type'].isin(["Research Councils","UK Charity (QR)","EU Charity (QR)","Non-EU Charity (QR)", "UK Charity (no QR)"])
)
# &
# (df_R12t['Project Customer'] == "Wellcome Trust")



]




# 
# 
# ((df_R12t['Project Customer'] == "European Commission") & (df_R12t['Project Funding Type'] == "EU Government")) | ((df_R12t['Project Funding Type'] == "Research Councils") | (df_R12t['Project Funding Type'] == "UK Charity (QR)") | (df_R12t['Project Funding Type'] == "EU Charity (QR)")|(df_R12t['Project Funding Type'] == "Non-EU Charity (QR)")| (df_R12t['Project Funding Type'] == "UK Charity (no QR)"))




# ----------------------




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


df_grantImportFile['Project Start Date'] = pd.to_datetime(df_grantImportFile['Project Start Date'])
df_grantImportFile['StartYear'], df_grantImportFile['StartMonth'], df_grantImportFile['StartDay'] = df_grantImportFile['Project Start Date'].dt.year, df_grantImportFile['Project Start Date'].dt.month, df_grantImportFile['Project Start Date'].dt.day

df_grantImportFile['Announced End Date'] = pd.to_datetime(df_grantImportFile['Announced End Date'])
df_grantImportFile['EndYear'], df_grantImportFile['EndMonth'], df_grantImportFile['EndDay'] = df_grantImportFile['Announced End Date'].dt.year, df_grantImportFile['Announced End Date'].dt.month, df_grantImportFile['Announced End Date'].dt.day

##New code

# df_grantImportFile['Flag'] = np.where((df_grantImportFile['Project Customer'].isin(rf_funders)) & (df_grantImportFile['Customer Relationship']=='Non-Paying (Primary)'),"NL","")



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


df_grantImportFile.to_csv('output/grantimport.csv', index = False, header=True, encoding = 'utf-8-sig')
	

