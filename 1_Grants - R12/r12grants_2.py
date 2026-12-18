
# Written by    David Saunders
# Created
# Last updated   20-Jul-2023 Update for Dimensions funder names, and import where no existing Prop ID (instead of existing funder ref)
# Description:
# Produces a list of R12 grants to import where a) funder is a RF funder. b) funding type is Research Councils, Charity etc. and c) funder ref matches RF ref (following reference string cleaning). Then imports where no existing Prop ID, and not one of the CRUK grnts directly imported from ResFish. ]


# CHANGELOG
# 07/08/26: Removed string manipulation on CRUK and MRC funder references as no longer needed for that format
# 23/05/24: Add check for PropID against all inst sources, and not just highest precedence, otherwise will miss PropID where DImensions record
# 06/10/23 Remove RF Funder flag

import pandas as pd
import numpy as np
import time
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
# preemptively normalize R12 names to ResFish names (not in Dimensions)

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

# FYI - list of prop IDs I couldn;t fnd in R12 so may create duplicates
# 
# ['RF_CRUK-24769','RF_CRUK-23969','RF_CRUK-23970','RF_CRUK-19276','RF_CRUK-18357','RF_CRUK-12933','RF_CRUK-23279','RF_CRUK-14189','RF_CRUK-24602','RF_CRUK-11563','RF_CRUK-20407','RF_CRUK-19909','RF_CRUK-19277','RF_CRUK-16049','RF_CRUK-16945','RF_CRUK-12190','RF_CRUK-17496','RF_CRUK-17201','RF_CRUK-22907','RF_CRUK-11564','RF_CRUK-22906','RF_CRUK-15677']


#READ DATA, SET DATES DATA TYPE

df_R12t = pd.read_csv('../input/r12_grants.csv', encoding='utf-8',parse_dates=True, dtype={'Oracle Project ID': str})
df_R12t = df_R12t.dropna(subset=['Project Customer'])

df_RF = pd.read_csv('../input/rf_grants.csv', encoding='utf-8',parse_dates=True)


#RENAME HEADINGS

df_RF = df_RF.rename(columns={'Award Reference': 'ProjectNumber','Title': 'RFAwardTitle'})
df_R12t = df_R12t.rename(columns={'Project Name': 'R12AwardTitle','Project Number':'Oracle Reference'})

#FORMAT DATES
# df_RF['Award End Date'] = pd.to_datetime(df_RF['Award End Date'],dayfirst=True)
# df_R12t['Announced End Date'] = pd.to_datetime(df_R12t['Announced End Date'],dayfirst=True)

#CLEAN FUNDER REFERENCE DATA (# AND TRAILING SPACES)

df_R12t['ProjectNumber'] = df_R12t['Customer Order Number'].str.split('#').str[0]
df_R12t['ProjectNumber'] = df_R12t['ProjectNumber'].str.strip()
df_R12t['Oracle Project ID'] = df_R12t['Oracle Project ID'].astype('string')
df_R12t['Oracle Project ID'] = df_R12t['Oracle Project ID'].str.strip()



#CLEAN MRC REFERENCES (REMOVE /* WHERE REF IS G*)

#CLEAN MRC REFERENCES (REMOVE /* WHERE REF IS G*)

# df_R12t_mrc = df_R12t.loc[(df_R12t['Project Customer'] == 'Medical Research Council') & (df_R12t['Customer Order Number'].str[0] == 'G')]
# df_R12t_cruk = df_R12t.loc[(df_R12t['Project Customer'] == 'Cancer Research UK') & (df_R12t['Customer Order Number'].str.contains('/A'))]
# 
# print('mrcg',len(df_R12t_mrc))
# print('cruka',len(df_R12t_cruk))
# 
# df_R12t['Customer Order Number'] = np.where((df_R12t['Project Customer'] == 'Medical Research Council') & (df_R12t['Customer Order Number'].str[0] == 'G'), df_R12t['Customer Order Number'].str.split('/')[0],df_R12t['Customer Order Number'])
# df_R12t['Customer Order Number'] = np.where((df_R12t['Project Customer'] == 'Medical Research Council') & (df_R12t['Customer Order Number'].str[0] == 'G'), df_R12t['Customer Order Number'].str.split('-')[0],df_R12t['Customer Order Number'])
# df_R12t['Customer Order Number'] = np.where((df_R12t['Project Customer'] == 'Medical Research Council') & (df_R12t['Customer Order Number'].str[0] == 'G'), df_R12t['Customer Order Number'].str.split(' ')[0],df_R12t['Customer Order Number'])
# df_R12t['Customer Order Number'] = df_R12t['Customer Order Number'].str.strip()
# 
# 
# 
# #CLEAN CRUK REFERENCES (USE STRING AGTER /A)
# df_R12t['Customer Order Number'] = np.where((df_R12t['Project Customer'] == 'Cancer Research UK') & (df_R12t['Customer Order Number'].str.contains('/A')), df_R12t['Customer Order Number'].str.split('/A')[1],df_R12t['Customer Order Number'])


# UDATE FOR DIMENSIONS MATCHING



df_R12t['Project Customer'] = df_R12t['Project Customer'].apply(tidyfunder_dim)


# UDATE FOR RF MATCHING

df_R12t['Project Customer'] = df_R12t['Project Customer'].apply(tidyfunder_rf)

# df_R12t.to_csv('output/test.csv',  header=True)


print('R12 task rows: ', len(df_R12t.index))
df_R12t = df_R12t.dropna(subset=['ProjectNumber'])
print('R12 task rows less blank refs: ', len(df_R12t.index))


#FILTER R12 DATA AND PRINT R12 COUNTS Pt.2
df_R12t = df_R12t.drop_duplicates(['ProjectNumber'], keep='first')
print('R12 grants (dedup tasks): ', len(df_R12t))

df_R12t = df_R12t.loc[df_R12t['Studentship'] != 'Yes']
print('R12 grants remove studentships: ', len(df_R12t))


#USE FUNDERS FROM RF MEMBER LIST
df_funders = pd.read_csv('../input/rf_funders.csv', encoding='latin-1')
rf_funders = set(df_funders['funder'])
print('Number of RF funders: ', len(rf_funders))



#FILTER BY RF FUNDER AND TYPE
#df_R12_filter_bytype = df_R12t.loc[(df_R12t['Project Customer'] != "National Institute for Health Research") & (df_R12t['Project Customer'] != "Cancer Research UK") & ((df_R12t['Project Funding Type'] == "Research Councils") | (df_R12t['Project Funding Type'] == "UK Charity (QR)") | (df_R12t['Project Funding Type'] == "EU Charity (QR")|(df_R12t['Project Funding Type'] == "Non-EU Charity (QR)"))]

#INCLUDE CANCER RESEARCH UK
df_R12_filter_bytype = df_R12t.loc[(df_R12t['Project Customer'] != "National Institute for Health Research") & ((df_R12t['Project Funding Type'] == "Research Councils") | (df_R12t['Project Funding Type'] == "UK Charity (QR)") | (df_R12t['Project Funding Type'] == "EU Charity (QR")|(df_R12t['Project Funding Type'] == "Non-EU Charity (QR)"))]
# df_R12_filter_bytype = df_R12t.loc[((df_R12t['Project Funding Type'] == "Research Councils") | (df_R12t['Project Funding Type'] == "UK Charity (QR)") | (df_R12t['Project Funding Type'] == "EU Charity (QR")|(df_R12t['Project Funding Type'] == "Non-EU Charity (QR)"))]

THIS IS THE NEW CODE TO BE TESTED. IF OK then change to = NIHR

# funding_types = [
#     "Research Councils",
#     "UK Charity (QR)",
#     "EU Charity (QR)",
#     "Non-EU Charity (QR)",
# ]

NEW - MIMICS ECISTING

# df_R12_filter_bytype = df_R12t.loc[
#     (df_R12t["Project Customer"] != "National Institute for Health Research")
#     & (df_R12t["Project Funding Type"].isin(funding_types))
# ]

NEW - INCLUDES NIHR

# df_R12_filter_bytype = df_R12t.loc[
#     (df_R12t["Project Customer"] != "National Institute for Health Research")
#     & (df_R12t["Project Funding Type"].isin(funding_types))
# ]



df_R12_filter_bytype = df_R12_filter_bytype.loc[df_R12_filter_bytype['Project Customer'].isin(rf_funders)==True ]
df_R12_filtered = df_R12_filter_bytype




#PRINT COUNTS FOR R12 DATA, AND WRITE TO CSV

print('R12 filtered for Rf funder and type: ', len(df_R12_filter_bytype.index))

# df_R12_filtered.to_csv('output/df_R12Filtered.csv',  header=True)

#COUNT RESEARCHFISH

print('\n')
print('RF grant records: ', len(df_RF))

#REMOVE STUDENTS
# df_RF = df_RF.loc[(df_RF['PI_or_Student'] != "Student")]
# print('less students: ', len(df_RF))
# df_RF.to_csv('output/df_RF.csv',  header=True)

#COMPARE RF AND R12 - FILTER BY LAST COLUMN

dfmergeRFR12 = pd.merge(df_RF, df_R12_filtered, on='ProjectNumber', how='outer', indicator='Exist')

#COUNT MATCHES AND OUTPUT TO CSV
# dfmergeRFR12.to_csv('output/merge.csv',  header=True)
#dfR12RF = dfmergeRFR12.loc[dfmergeRFR12['Exist'] == 'both']

dfR12RF = dfmergeRFR12.loc[(dfmergeRFR12['Exist'] == 'both') & (dfmergeRFR12['Funder'] == dfmergeRFR12['Project Customer'])]
df_NoFunderMatch = dfmergeRFR12.loc[(dfmergeRFR12['Exist'] == 'both') & (dfmergeRFR12['Funder'] != dfmergeRFR12['Project Customer'])]



print('\n')
print('In both (funder and ref matches):  ', dfR12RF['ProjectNumber'].count())

dfR12RF.to_csv('output/both.csv',  header=True)
dfR12only = dfmergeRFR12.loc[dfmergeRFR12['Exist'] == 'right_only']
print('R12 only:  ', len(dfR12only))
# dfR12only.to_csv('output/R12only.csv',  header=True)
dfRFonly = dfmergeRFR12.loc[dfmergeRFR12['Exist'] == 'left_only']
print('In RF only:  ', len(dfRFonly))
# dfRFonly.to_csv('output/RFonly.csv',  header=True)

print('Ref matches but funder doesn\'t', len(df_NoFunderMatch))
# df_NoFunderMatch.to_csv('output/NoFunderMatch.csv',  header=True)


#TITLE DISCREPANCIES (NB. CASE INSENSITIVE COMPARISON)
# dftitle = dfR12RF.loc[dfR12RF['RFAwardTitle'].str.lower() != dfR12RF['R12AwardTitle'].str.lower()]
# print('In both but title mismatch:  ',dftitle['ProjectNumber'].count())
# dftitle.to_csv('output/titles.csv',  header=True)

#CHECK WHERE TITLE MATCHES BUT NUMBER DOESN'T
# dftitlematch = dfmergeRFR12.loc[dfmergeRFR12['RFAwardTitle'].str.lower() == dfmergeRFR12['R12AwardTitle'].str.lower()]
# dftitlematch = dftitlematch.loc[dftitlematch['Exist'] != 'both']
# print('Title matches number doesnt(i.e. format issue):', dftitlematch['ProjectNumber'].count())

#GET SET OF EXISTING GRANTS
df_SEgrants = pd.read_csv('../input/se_grants_inst_sql.csv',dtype={'Proprietary ID': str})
# df_SEgrants['Proprietary ID'] = df_SEgrants['Proprietary ID'].astype(str)
df_SEgrants['Proprietary ID'] = df_SEgrants['Proprietary ID'].str.strip()
se_inst_propid_set = set(df_SEgrants['Proprietary ID'])


# COMPARE WITH EXISTING SET
df_grantImportFile = dfR12RF.loc[dfR12RF['Oracle Project ID'].isin(se_inst_propid_set)== False]
df_grantExists = dfR12RF.loc[dfR12RF['Oracle Project ID'].isin(se_inst_propid_set)== True]

print('Number of grants to import:  ',len(df_grantImportFile))
print('Number of grants exist PropID:  ',len(df_grantExists))

# EXLUDE CRUK ALREADY IKPORTE DIRECTLY FROM RESFISH

df_grantImportFile = df_grantImportFile.loc[df_grantImportFile['Oracle Project ID'].isin(cruk_exclude)==False]
print('count after cruk',len(df_grantImportFile))

df_grantImportFile['Project Start Date'] = pd.to_datetime(df_grantImportFile['Project Start Date'])
df_grantImportFile['StartYear'], df_grantImportFile['StartMonth'], df_grantImportFile['StartDay'] = df_grantImportFile['Project Start Date'].dt.year, df_grantImportFile['Project Start Date'].dt.month, df_grantImportFile['Project Start Date'].dt.day

df_grantImportFile['Announced End Date'] = pd.to_datetime(df_grantImportFile['Announced End Date'])
df_grantImportFile['EndYear'], df_grantImportFile['EndMonth'], df_grantImportFile['EndDay'] = df_grantImportFile['Announced End Date'].dt.year, df_grantImportFile['Announced End Date'].dt.month, df_grantImportFile['Announced End Date'].dt.day

df_grantImportFile = df_grantImportFile[[
'Oracle Project ID',
'ProjectNumber',
'RFAwardTitle', 
# 'R12AwardTitle', 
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

df_grantImportFile.to_csv('output/grantimport.csv',  index = False, header=True)
print('File written')
