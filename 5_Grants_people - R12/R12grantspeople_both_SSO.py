
import pandas as pd

# mytype = input('is this r12 or r12internal?')
# 
# if mytype == 'r12':
#     r12file = '../input/r12_grants.csv'
# elif mytype == 'r12internal':
#     r12file = '../input/r12_grants_internal.csv'
#     
    
    
# -------------
# TEST BIT TO CONCATENATE
df_r12 = pd.read_csv('../input/r12_grants.csv', encoding='utf-8',parse_dates=True, dtype={'Oracle Project ID':str})
df_r12['Oracle Project ID'] = df_r12['Oracle Project ID'].str.strip()

df_r12int = pd.read_csv('../input/r12_grants_internal.csv', encoding='utf-8',parse_dates=True, dtype={'Oracle Project ID':str, 'Customer Order Number':str})
df_r12int['Oracle Project ID'] = df_r12int['Oracle Project ID'].str.strip()

df_R12t = pd.concat([df_r12, df_r12int])

# 
# -------------

#OPEN R12 TASKS

print('\n')
print('#Open R12 tasks')
print('---------------------------------------')


#n.b. Problems importing as utf-8 so used latin-1
# ADD BACK IN IF USING INPUT
# df_R12t = pd.read_csv(r12file, encoding='utf-8',parse_dates=True, dtype={'Oracle Project ID':str, 'Customer Order Number':str})
# df_R12t['Oracle Project ID'] = df_R12t['Oracle Project ID'].str.strip()




#CHECK DATA TYPES AND DF COLUMN NAMES
#print(df_RF.dtypes)
#print(df_RF.columns)


#COUNT
print('R12 task rows: ', len(df_R12t.index))
# df_R12t.to_csv('output/blanks.csv',  header=True)


#REMOVE BLANK CUSTOMER ORDER NUMBERS. REMOVED OM 27/3/18
#df_R12t = df_R12t.dropna(subset=['Customer Order Number'])
#print('R12 task rows remove blank refs: ', len(df_R12t.index))
# df_R12t.to_csv('output/remove.csv',  header=True)

#SELECT COLUMNS
df_pm = df_R12t[['Customer Order Number','Project Manager', 'Project Manager SSO','Oracle Project ID']]
df_tm = df_R12t[['Customer Order Number','Task Manager', 'Task Manager SSO','Oracle Project ID']]

print('Project manager task rows count: ', len(df_pm))
print('Task manager records task rows count: ', len(df_tm))

df_pm1 = df_pm.loc[df_pm['Project Manager'].notnull()]
df_tm1 = df_tm.loc[df_tm['Task Manager'].notnull()]


# df_tm1.to_csv('output/tm.csv',  header=True)
# df_pm1.to_csv('output/pm.csv',  header=True)

#CONCAT
df_pm1.columns = ['Customer Order Number','Person','r12SSO','Oracle Project ID']
df_tm1.columns = ['Customer Order Number','Person','r12SSO','Oracle Project ID']
df_3 = pd.concat([df_pm1, df_tm1])
print('Total concat task rows: ', len(df_3.index))
# df_3.to_csv('output/tmpm.csv',  header=True)

#REMOVE ALL TEXT AFTER # FOR 'R12 PROJECT CUSTOMER' (FUNDER REF)
df_3['Customer Order Number'] = df_3['Customer Order Number'].str.split('#').str[0]
df_3['Customer Order Number'] = df_3['Customer Order Number'].str.strip()
#df_3['ProjectNumber'] = df_3['Customer Order Number'].str.strip()

###DAVE - NEED TO DEDUP ON PROJECT NUMBER NOT CUST ORDER NUMBER


#DEDUP
print('PM/TM rows: ', len(df_3.index))
df_4 = df_3.drop_duplicates(subset=['Oracle Project ID','Person'], keep='first')

print('PM/TM grant rows (task rows dedup: ', len(df_4.index))
# df_4.to_csv('output/r12people2.csv',  header=True)


#OPEN SE GRANTS (CREATE SET OF FUNDER REFS)


#FILTER OFF GRANT ROWS NOT IN SE (BY FUNDER REF)

print('\n')
print('#Select grants in SE')
print('---------------------------------------')



df_SEgrants = pd.read_csv('../input/se_grants_inst_sql.csv',dtype={'Proprietary ID':str})

dfSet = set(df_SEgrants['Proprietary ID'])


print('SE Grants set', len(dfSet))


df_6 = df_4.loc[df_4['Oracle Project ID'].isin(dfSet)== True]


print('Grant-person links where grant in SE: ', len(df_6.index))

# df_5.to_csv('output/grant_people_links.csv',  header=True)





#FILTER OFF PEOPLE NOT IN SE (BY SSO)

# REMOVED AS SHOULDN'T NEED TO LOOKUP NOW WE HAVE SSO
#LOOKUP SSO
# df_SSO = pd.read_csv('../input/r12_usernames.csv', encoding = 'utf-8-sig')
# df_6 = pd.merge(df_SSO, df_5, left_on='Full Name', right_on='Person', how='inner')
# df_6 = df_6.rename(columns={'User Name': 'R12Username'})
#Renmoved this but added back in
df_6['r12SSO'] = df_6['r12SSO'].str.lower()
# df_6.to_csv('output/addedSSO.csv',  header=True)
print('Grant-person links where grant in SE (SSO added): ', len(df_6.index))
print('\n')
print('#Select users in SE')
print('---------------------------------------')

#OPEN SE USERS
# df_users = pd.read_csv('../input/se_users.csv', encoding='latin-1',parse_dates=True, dtype={'Employee No [BizTalk] (Generic18)': str})
df_users = pd.read_csv('../input/se_users.csv', encoding='latin-1',parse_dates=True)

userlist = df_users['Username'].tolist()
print('Staff in list (SSO)',(len(userlist)))
userset = set(userlist)
print('Staff in set (SSO)',(len(userset)))
df_7 = df_6.loc[df_6['r12SSO'].isin(userset)== True]
# df_7.to_csv('output/grantpeopleinSE.csv',  header=True)

print('Grant-person links where user in SE:',len(df_7.index))

#LOOK UP GRANTID FROM SE

print('\n')
print('#Lookup Grant ID from SE')
print('---------------------------------------')
df_8 = pd.merge(df_SEgrants[['Funder reference', 'Grant ID', 'Proprietary ID']], df_7, left_on='Proprietary ID', right_on='Oracle Project ID', how ='inner')
df_8['Grant ID'] = df_8['Grant ID'].astype(str)
df_8['Link'] = df_8['Grant ID'] + '_' + df_8['r12SSO']
# df_8.to_csv('output/addedobjID.csv',  header=True)

print('Check - records in SE: ', len(df_8.index))


#OPEN GRANT-PERSON LINKS FROM SE

print('\n')
print('#Select non-existing grant-person links')
print('---------------------------------------')
df_selinks = pd.read_csv('../input/se_user_links.csv',parse_dates=True, encoding = 'utf-8-sig')
# df_selinks.to_csv('output/df_selinks1.csv',  header=True)
#create obj-user link field
df_selinks['Object ID'] = df_selinks['Object ID'].astype(str)
df_selinks['Link'] = df_selinks['Object ID'] + '_' + df_selinks['Username']
# df_selinks.to_csv('output/df_selinks.csv',  header=True)
print('Existing grant-person links in SE: ', len(df_selinks.index))

#FILTER OFF WHERE GRANT PERSON LINKS EXIST

df_10 = pd.merge(df_8, df_selinks[['Username', 'Object ID', 'Link']], on='Link', how='outer', indicator=True)
df_11 = df_10.loc[df_10['_merge']=='left_only']
df_12 = df_10.loc[df_10['_merge']=='both']


print('Link already exists :  ',len(df_12.index))
print('Number of links to import (not existing):  ',len(df_11.index))


df_11 = df_11.drop_duplicates(subset=['r12SSO','Proprietary ID'], keep='first')
df_12 = df_12.drop_duplicates(subset=['r12SSO','Proprietary ID'], keep='first')

print('Link already exists dedup :  ',len(df_12.index))
print('Number of links to import (not existing dedup):  ',len(df_11.index))

print('---------------------------------------')
df_11.to_csv('output/importuserlinks.csv',  header=True)
# df_12.to_csv('output/linkexists.csv',  header=True)



