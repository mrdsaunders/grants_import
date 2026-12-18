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
        endday.text = row[10]
        endmonth = ET.SubElement (date, 'month')
        endmonth.text = row[11]
        endyear = ET.SubElement (date, 'year')
        endyear.text = row[12]

                
        data = ET.tostring(root).decode()
        
        print(data)
    #         data = ET.tostring(root, encoding='utf8').decode()


