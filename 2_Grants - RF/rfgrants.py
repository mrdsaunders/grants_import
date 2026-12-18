# CHANGELOG
# 06/10/23: Remove REsfish Fuder flag

import pandas as pd

#READ DATA, SET DATES DATA TYPE
#n.b. there were problems importing as utf-8 so used latin-1

print('\n')
print('#Read RF and R12 data from file, rename columns, set data types')
print('---------------------------------------')


df_RF = pd.read_csv('../input/rf_grants.csv', encoding='utf-8-sig',parse_dates=True)



print('Data read')

#RENAME HEADINGS
df_RF['Agreement ID'] = df_RF['Agreement ID'].astype(str)

df_RF['ProprietaryID'] = 'RF_' + df_RF['Agreement ID']


#FORMAT DATES
# df_RF['Award End Date'] = pd.to_datetime(df_RF['Award End Date'],dayfirst=True)



print('\n')
print('#Process R12')
print('---------------------------------------')


#df_RF1 = df_RF.loc[df_RF['PI_or_Student'] != 'Student']
#print('RF less students: ', df_RF1['Award Reference'].count())
# df_RF2 = df_RF.loc[df_RF['Funder'] == 'National Institute for Health Research']
df_RF2 = df_RF.loc[df_RF['Funder'] == 'National Institute for Health and Care Research']
#df_RF2 = df_RF.loc[(df_RF['Funder'] == 'Cancer Research UK')|(df_RF['Funder'] == 'National Institute for Health Research')]




#***Note to Dave, need to think about how to toal these, if row is both funder or type***
#PRINT COUNTS FOR R12 DATA, AND WRITE TO CSV
print('NIHR count: ', df_RF2['Award Reference'].count())



#CREATE SET OF SE GRANT REFS (RUN GRANT API FIRST)

print('\n')
print('#Open SE grants')
print('---------------------------------------')

df_SEgrants = pd.read_csv('../input/se_grants_inst_sql.csv', encoding='Latin-1')


grants_se = df_SEgrants['Funder reference'].tolist()

print('\n')
print('Compare with existing SE grants:')
print('---------------------------------------')

print('Items in SE Grants', len(grants_se))


dfSet = set(grants_se)

print('Items in SE Grants dedup', len(dfSet))

df_grantImportFile = df_RF2.loc[df_RF2['Award Reference'].isin(grants_se)== False]
print('Number of grants to import:  ',df_grantImportFile['Award Reference'].count())
df_grantexists = df_RF2.loc[df_RF2['Award Reference'].isin(grants_se)== True]
print('Number of grants already exist:  ',df_grantexists['Award Reference'].count())



#CREATE IMPORT FILE

import time
timestr = time.strftime("%Y-%m-%d %H:%M:%S")

#Add in flag for RF funders
# df_grantImportFile['Resfish funder']='Y'
df_grantImportFile['Data source']='RF'
df_grantImportFile['Oracle Reference']= None



df_grantImportFile['Award Start Date'] = pd.to_datetime(df_grantImportFile['Award Start Date'])
df_grantImportFile['StartYear'], df_grantImportFile['StartMonth'], df_grantImportFile['StartDay'] = df_grantImportFile['Award Start Date'].dt.year, df_grantImportFile['Award Start Date'].dt.month, df_grantImportFile['Award Start Date'].dt.day

df_grantImportFile['Award End Date'] = pd.to_datetime(df_grantImportFile['Award End Date'])
df_grantImportFile['EndYear'], df_grantImportFile['EndMonth'], df_grantImportFile['EndDay'] = df_grantImportFile['Award End Date'].dt.year, df_grantImportFile['Award End Date'].dt.month, df_grantImportFile['Award End Date'].dt.day


#df_grantImportFile = df_grantImportFile[['Institutional Reference','Award Reference', 'ID','Award Title','Funding Organisation','Award Start Date','Award End Date']]
df_grantImportFile = df_grantImportFile[[
'ProprietaryID',
'Award Reference',
'Title', 
'Funder',
'Oracle Reference', #Blank column
'Award Start Date',
'Award End Date',
'StartDay',
'StartMonth',
'StartYear',
'EndDay',
'EndMonth',
'EndYear'
]]
# df_grantImportFile.to_csv('output/grantimportpre.csv',  header=True)


df_grantImportFile.to_csv('output/grantimport.csv',  index = False, header=True)

print('File written')



