
import pandas as pd

#OPEN RF GRANTS
#n.b. Problems importing as utf-8 so used latin-1
df_RF = pd.read_csv('../input/rf_grants.csv', encoding='utf-8-sig',parse_dates=True)


#CHECK DATA TYPES AND DF COLUMN NAMES
#print(df_RF.dtypes)
#print(df_RF.columns)

#RENAME COLUMNS
#df_R12t = df_R12t.rename(columns={'Customer Order Number': 'ProjectNumber'})

#SELECT COLUMNS
df_1 = df_RF[['PI Email','Award Reference','Title']]

print('#Open RF grants')
print('---------------------------------------')
#COUNT
print('RF rows: ', len(df_RF.index))


# df_1.to_csv('output/RFrows.csv',  header=True)


#OPEN SE GRANTS AND CREATE SET OF FUNDER REFS

df_SEgrants = pd.read_csv('../input/se_grants_inst_sql.csv')
df_SEgrants = df_SEgrants.rename(columns={'Grant ID': 'ID'})
# df_SEgrants.to_csv('output/df_SEgrants.csv',  header=True)


grants_se = df_SEgrants['Funder reference'].tolist()

print('\n')
print('#Open SE grants')
print('---------------------------------------')

print('SE grants list:', len(grants_se))

grantset = set(grants_se)

print('SE Grants set', len(grantset))


#FILTER OFF GRANT ROWS NOT IN SE (BY FUNDER REF)
df_2 = df_1.loc[df_1['Award Reference'].isin(grantset)== True]

print('\n')
print('#Filter off grants not in SE')
print('---------------------------------------')

print('RF/SE Grants match: ', df_2['Award Reference'].count())

# df_2.to_csv('output/grant_people_links.csv',  header=True)


#FILTER OFF PEOPLE NOT IN SE (BY EMAIL)
df_users = pd.read_csv('../input/se_users.csv', encoding='utf-8-sig',parse_dates=True, dtype={'Employee No [BizTalk] (Generic18)': str})
#df_users = df_users.rename(columns={'Employee No [BizTalk] (Generic18)': 'StaffID'})

print('\n')
print('#Filter off people not in SE (by email)')
print('---------------------------------------')
userlist = df_users['Email'].tolist()
print('SE email list',(len(userlist)))
userset = set(userlist)
print('SE email set',(len(userset)))



df_3 = df_2.loc[df_2['PI Email'].isin(userset)== True]
# df_3.to_csv('output/grantpeopleinSE.csv',  header=True)

print('RF users in SE (by email):',len(df_3.index))

#LOOKUP SE USERNAME

df_4 = pd.merge(df_users[['Username', 'Email']], df_3, left_on='Email', right_on='PI Email', how ='inner')
# df_4.to_csv('output/addedemail.csv',  header=True)
print('\n')
print('#Lookup SE username')
print('---------------------------------------')
print('RF Grant and User in SE: ', len(df_4.index))
print('why does df_4 SE and grant match not equal df_6, the same looked up with funder ref in SE')

#LOOKUP SE GRANT OBJECT ID
df_5 = pd.merge(df_SEgrants[['Funder reference', 'ID', 'Proprietary ID']], df_4, left_on='Funder reference', right_on='Award Reference', how ='inner')
df_5['ID'] = df_5['ID'].astype(str)
df_5['Link'] = df_5['ID'] + '_' + df_5['Username']

# df_5.to_csv('output/addedobjID.csv',  header=True)
print('\n')
print('#Lookup SE GrantID')
print('---------------------------------------')
print('Add in Grant ID check: ', len(df_5.index))


#OPEN SE GRANT-PERSON LINKS (GRANTID-USERNAME)
# change from utf-8 to latin-1 02/12/2021
df_selinks = pd.read_csv('../input/se_user_links.csv',parse_dates=True, encoding = 'utf-8-sig')
df_selinks = df_selinks.rename(columns={'Username': 'UsernameSE'})


df_selinks['Object ID'] = df_selinks['Object ID'].astype(str)
df_selinks['Link'] = df_selinks['Object ID'] + '_' + df_selinks['UsernameSE']


# df_selinks.to_csv('output/selinks.csv', header=True)

#FILTER OFF EXISTING GRAN-PERSON LINKS
df_6 = pd.merge(df_5, df_selinks[['UsernameSE', 'Object ID', 'Link']], on='Link', how='outer', indicator=True)
df_7 = df_6.loc[df_6['_merge']=='left_only']
df_8 = df_6.loc[df_6['_merge']=='both']


print('To import: ', len(df_7.index))


# df_7.to_csv('output/merge.csv',  header=True)
print('\n')
print('#Open and filter off by existing grant-pubs links')
print('---------------------------------------')
print('RF lookup SSO, username: ', len(df_6.index))

print('\n')
print('#Write files')
print('---------------------------------------')
# df_7.to_csv('output/importRFpeople.csv',  header=True)
# df_8.to_csv('output/linkexists.csv',  header=True)


####E ND OF NEW BIT

df_7 = df_7.drop_duplicates(['Link'], keep='first')
df_8 = df_8.drop_duplicates(['Link'], keep='first')
#WRITE FILES
# df_8.to_csv('output/linkexists.csv',  header=True)
df_7.to_csv('output/importuserlinks.csv',  header=True)

print('Link already exists :  ',len(df_8))
print('Number of links to import (not existing):  ',len(df_7))