import shutil
import xml.etree.ElementTree as ET
import csv
import requests
from requests.auth import HTTPBasicAuth
import time

# CHANGELOG
# 06/10/23: Updated for new generic output file from all processes

#FIRSTLY, SET TO USE PROD OR QA ENDPOINT
url = 'https://oxris.ox.ac.uk:8091/secure-api/v6.13/'
# url = 'https://qa.oxris.ox.ac.uk:8091/secure-api/v5.5/'

print('Importing to ',url)


open('apilogs/importlog.csv', 'w').close()
with open('grantimport.csv', encoding='utf-8-sig') as csvfile:
    # counter for number of records
    x = 0
    
    # counters for API response code
    count200 = 0
    count201 = 0
    count400 = 0
    count404 = 0
    print('Row no.', 'Resp code', 'Prop ID')

    readCSV = csv.reader(csvfile, delimiter=',')
    next(readCSV)
    for row in readCSV:
        x=x+1
        
        propid = row[0]
        
        root = ET.Element('import-record', {'type-id': '1', 'xmlns': 'http://www.symplectic.co.uk/publications/api'})

        native = ET.SubElement(root, 'native')

        if row[4]:
            instref = ET.SubElement(native, 'field', name='institution-reference')
            text = ET.SubElement(instref, 'text')
            text.text = row[4]

    
        funderref = ET.SubElement(native, 'field', name='funder-reference')
        text = ET.SubElement(funderref, 'text')
        text.text = row[1]

        title = ET.SubElement(native, 'field', name='title')
        text = ET.SubElement(title, 'text')
        text.text = row[2]

        fundername = ET.SubElement(native, 'field', name='funder-name')
        text = ET.SubElement(fundername, 'text')
        text.text = row[3]

        #datasource = ET.SubElement(native, 'field', name='c-datasource')
        #text = ET.SubElement(datasource, 'text')
        #text.text = row[17]

        field = ET.SubElement (native, 'field', name='start-date')
        date = ET.SubElement (field, 'date')
        startday = ET.SubElement (date, 'day')
        startday.text = row[7]
        startmonth = ET.SubElement (date, 'month')
        startmonth.text = row[8]
        startyear = ET.SubElement (date, 'year')
        startyear.text = row[9]

        field = ET.SubElement (native, 'field', name='end-date')
        date = ET.SubElement (field, 'date')
        endday = ET.SubElement (date, 'day')
        endday.text = str(row[10])
        endmonth = ET.SubElement (date, 'month')
        endmonth.text = str(row[11])
        endyear = ET.SubElement (date, 'year')
        endyear.text = str(row[12])

                
        data = ET.tostring(root).decode()
        # data = ET.tostring(root, encoding='utf-8-sig').decode()
        # print(title)
        
        print(data)


            #print(data)
        headers = {'content-type': 'text/xml'}
        r = requests.put(url + 'grant/records/source-3/' + propid,auth=HTTPBasicAuth('Davetest', 'Symplectic04'), data=data, headers=headers)
        
        print(r.text)
        
        if r.status_code == 200:
            count200 = count200 + 1
        if r.status_code == 201:
            count201 = count201 + 1
        if r.status_code == 400:
            count400 = count400 + 1
        if r.status_code == 404:
            count404 = count404 + 1
        #with open('apilogs/grantsimport' + Timestamp: {: % Y - % m - % d % H: % M: % S}.format(datetime.datetime.now()) + '.csv', 'a', encoding = 'utf-8') as f:
        with open('apilogs/importlog.csv','a', encoding = 'utf-8-sig') as f:
        #logdata = row[0] + r.status_code+ r.text
            f.write(row[0] + ',' + str(r.status_code)+  "\n" )
            print(x, r.status_code, row[1])



        # if r.status_code == 200:
        # with open('../GrantsProj2/input/grantsSE_QA.xml', 'w', encoding='utf-8') as f:
        # f.write(r.text)

#total number of calls made
print('Total rows:',x)
#count of each response code
print('Count of response codes:')
print('200:', count200)
print('201:', count201)
print('400:', count400)
print('404:', count404)



shutil.copy('apilogs/importlog.csv', 'apilogs/importlog' + time.strftime('%Y%m%d_%H-%M-%S') + '.csv')
shutil.copy('grantimport.csv', 'apidata/grantimport' + time.strftime('%Y%m%d_%H-%M-%S') + '.csv')

#16 Nov 17 aded resp codes count and url choice