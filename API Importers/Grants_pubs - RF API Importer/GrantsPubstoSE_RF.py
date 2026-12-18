import xml.etree.ElementTree as ET
import csv
import requests
from requests.auth import HTTPBasicAuth
import shutil
import time


# CHANGELOG
# 23/11/2023: Updated link to use grant ID not PropID

start_time = time.time()

url = 'https://oxris.ox.ac.uk:8091/secure-api/v6.13/' 
#url = 'https://oxris-qa.bsp.ox.ac.uk:8091/secure-api/v5.5/'
#url = 'https://oxris-test.bsp.ox.ac.uk:8091/secure-api/v5.5/'
#url = 'https://oxris-supp.bsp.ox.ac.uk:8091/secure-api/v5.5/'

print('Endpoint ',url)


open('apilogs/importlog.csv', 'w').close()
x=0
with open('importpublinks.csv') as csvfile:
    # counter for number of records
    x = 0
    # counters for API response code
    count200 = 0
    count201 = 0
    count400 = 0
    count404 = 0

    print('Row', 'Resp code', 'PropID', 'PubID')

    readCSV = csv.reader(csvfile, delimiter=',')
    next(readCSV)
    for row in readCSV:
        x=x+1
        root = ET.Element('import-relationship')
        root.set('xmlns', 'http://www.symplectic.co.uk/publications/api')
        from_obj = ET.SubElement(root, "from-object")
        from_obj.text = 'publication(' + row[2] + ')'
        to_obj = ET.SubElement(root, "to-object")
#         to_obj.text = 'grant(source-source-3,pid-' + row[5] + ')'
        to_obj.text =  'grant(' + row[4] + ')'
        type = ET.SubElement(root, 'type-id')
        type.text = '2'
        
        data = ET.tostring(root).decode()
#         data = ET.tostring(root, encoding='utf8').decode()
        
 
        #print(data)
        headers = headers = {'content-type': 'text/xml'}
        r = requests.post(url + 'relationships', auth=HTTPBasicAuth('Davetest', 'Symplectic04'), data = data, headers = headers)
        if r.status_code == 200:
            count200 = count200 + 1
        if r.status_code == 201:
            count201 = count201 + 1
        if r.status_code == 400:
            count400 = count400 + 1
        if r.status_code == 404:
            count404 = count404 + 1

        with open('apilogs/importlog.csv','a', encoding = 'utf-8') as f:
        #logdata = row[0] + r.status_code+ r.text
            f.write(str(r.status_code) + ',' + row[5] + ',' + row[2]+ '\n' )
            print(x, r.status_code, row[5], row[2])
#total number of calls made
print('Total rows:',x)
#count of each response code
print('Count of response codes:')
print('200:', count200)
print('201:', count201)
print('400:', count400)
print('404:', count404)
            #print(r.text)
            #print(r.status_code)

        #if r.status_code == 200:
            #with open('../GrantsProj2/input/grantsSE_QA.xml', 'w', encoding='utf-8') as f:
                #f.write(r.text)
print("--- %s seconds ---" % (time.time() - start_time))

if url == 'https://oxris.ox.ac.uk:8091/secure-api/v5.5/':
    shutil.copy('apilogs/importlog.csv', 'apilogs/importlog' + time.strftime('%Y%m%d_%H-%M-%S') + '.csv')
    shutil.copy('importpublinks.csv', 'apidata/importpublinksRF' + time.strftime('%Y%m%d_%H-%M-%S') + '.csv')