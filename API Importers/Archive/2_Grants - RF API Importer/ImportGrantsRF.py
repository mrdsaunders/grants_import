import shutil
import xml.etree.ElementTree as ET
import csv
import requests
from requests.auth import HTTPBasicAuth
import time

# with open('grantimportfile.csv') as csvfile:
#     readCSV = csv.reader(csvfile, delimiter=',')
#     next(readCSV)
#     for row in readCSV:
#         print(row[0],row[1],row[2],row[3],row[4],row[5],row[6],row[7],row[8],row[9])
#         root = ET.Element('import-record')
#         root.set('xmlns', 'http://www.symplectic.co.uk/publications/api')
#         title = ET.SubElement(root, "title")
#         title.text = row[4]
#         to_obj = ET.SubElement(root, "to-object")
#         to_obj.text = 'grant(source-source-3,pid-' + row[2] + ')'
#         type = ET.SubElement(root, 'type-id')
#         type.text = '43'
#         tree = ET.ElementTree(root)
#         tree.write("test.xml")

#NEST STEP: Convert \ in PROP ID to _

#FIRSTLY, SET TO USE PROD OR QA ENDPOINT
#url = 'https://oxris-qa.bsp.ox.ac.uk:8091/secure-api/v5.5/'
url = 'https://oxris.ox.ac.uk:8091/secure-api/v5.5/'

print(url)
open('apilogs/importlog.csv', 'w').close()
with open('grantimport.csv', encoding='latin-1') as csvfile:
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
        root = ET.Element('import-record', {'type-id': '1', 'xmlns': 'http://www.symplectic.co.uk/publications/api'})
        # root = ET.Element('import record')
        # or root.set('xmlns', 'http://www.symplectic.co.uk/publications/api')
        # or root.set('type-id', '1')
        # root.attrib['type-id']='1'
        # root.attrib['xmlns']='http://www.symplectic.co.uk/publications/api'

        native = ET.SubElement(root, 'native')

      
        #instref = ET.SubElement(native, 'field', name='institution-reference')
        #text = ET.SubElement(instref, 'text')
        #text.text = row[8]

        resfishid = ET.SubElement(native, 'field', name='c-id-resfish')
        text = ET.SubElement(resfishid, 'text')
        text.text = row[2]

        funderref = ET.SubElement(native, 'field', name='funder-reference')
        text = ET.SubElement(funderref, 'text')
        text.text = row[3]

        title = ET.SubElement(native, 'field', name='title')
        text = ET.SubElement(title, 'text')
        text.text = row[4]

        #fundernamerf = ET.SubElement(native, 'field', name='c-fundername-resfish')
        #text = ET.SubElement(fundernamerf, 'text')
        #text.text = row[5]

        #resp = ET.SubElement(native, 'field', name='c-response_code-resfish')
        #text = ET.SubElement(resp, 'text')
        #text.text = row[6]

        #titleoracle = ET.SubElement(native, 'field', name='c-title-oracle')
        #text = ET.SubElement(titleoracle, 'text')
        #text.text = row[9]

        #fundingtype = ET.SubElement(native, 'field', name='funding-type')
        #text = ET.SubElement(fundingtype, 'text')
        #text.text = row[10]


        #status = ET.SubElement(native, 'field', name='status')
        #text = ET.SubElement(status, 'text')
        #text.text = row[13]

        fundername = ET.SubElement(native, 'field', name='funder-name')
        text = ET.SubElement(fundername, 'text')
        text.text = row[5]

        #fundertype = ET.SubElement(native, 'field', name='funder-type')
        #text = ET.SubElement(fundertype, 'text')
        #text.text = row[15]

        #rfuser = ET.SubElement(native, 'field', name='c-funderusesresfish')
        #text = ET.SubElement(rfuser, 'text')
        #text.text = row[16]

        #datasource = ET.SubElement(native, 'field', name='c-datasource')
        #text = ET.SubElement(datasource, 'text')
        #text.text = row[17]

        # field = ET.SubElement (native, 'field', name='start-date')

        # set multiple attributes another way
        # field = ET.SubElement (native, 'field', {'text':val,'xmlUrl':val,'htmlUrl':val})


        field = ET.SubElement (native, 'field', name='start-date')
        date = ET.SubElement (field, 'date')
        startday = ET.SubElement (date, 'day')
        startday.text = row[14]
        startmonth = ET.SubElement (date, 'month')
        startmonth.text = row[13]
        startyear = ET.SubElement (date, 'year')
        startyear.text = row[12]

        field = ET.SubElement (native, 'field', name='end-date')
        date = ET.SubElement (field, 'date')
        endday = ET.SubElement (date, 'day')
        endday.text = row[17]
        endmonth = ET.SubElement (date, 'month')
        endmonth.text = row[16]
        endyear = ET.SubElement (date, 'year')
        endyear.text = row[15]



        tree = ET.ElementTree(root)
        tree.write('test.xml', xml_declaration=True, encoding='utf-8')

        with open('test.xml', 'r', encoding='Latin-1') as myfile:
            data = myfile.read()
            #print(data)
            headers = {'content-type': 'text/xml'}
            r = requests.put(url + 'grant/records/source-3/' + row[1],auth=HTTPBasicAuth('Davetest', 'symplectic04'), data=data, headers=headers)

            if r.status_code == 200:
                count200 = count200 + 1
            if r.status_code == 201:
                count201 = count201 + 1
            if r.status_code == 400:
                count400 = count400 + 1
            if r.status_code == 404:
                count404 = count404 + 1
            #with open('apilogs/grantsimport' + Timestamp: {: % Y - % m - % d % H: % M: % S}.format(datetime.datetime.now()) + '.csv', 'a', encoding = 'utf-8') as f:
            with open('apilogs/importlog.csv','a', encoding = 'utf-8') as f:
            #logdata = row[0] + r.status_code+ r.text
                f.write(row[1] + ',' + str(r.status_code)+  "\n" )
                print(x, r.status_code, row[1])
                #print(r.text)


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

if url == 'https://oxris.bsp.ox.ac.uk:8091/elements-api/v4.9/':
    shutil.copy('apilogs/importlog.csv', 'apilogs/importlog' + time.strftime('%Y%m%d_%H-%M-%S') + '.csv')
    shutil.copy('importpublinks.csv', 'apidata/grantimportRF' + time.strftime('%Y%m%d_%H-%M-%S') + '.csv')


shutil.copy('apilogs/importlog.csv', 'apilogs/importlog' + time.strftime('%Y%m%d_%H-%M-%S') + '.csv')
shutil.copy('grantimport.csv', 'apidata/grantimportRF' + time.strftime('%Y%m%d_%H-%M-%S') + '.csv')

#16 Nov 17 aded resp codes count and url choice