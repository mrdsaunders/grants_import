import shutil
import xml.etree.ElementTree as ET
import csv
import requests
from requests.auth import HTTPBasicAuth
import time
from datetime import datetime


#FIRSTLY, SET TO USE PROD OR QA ENDPOINT
url = 'https://oxris.ox.ac.uk:8091/secure-api/v5.5/'
# url = 'https://qa.oxris.ox.ac.uk:8091/secure-api/v5.5/'

print('Importing to ',url)

funderdict = {
'Alzheimer\'s Research UK':'Alzheimer’s Research UK',
'Biotechnology & Biological Sciences Research Council':'Biotechnology and Biological Sciences Research Council',
'Biotechnology & Biological Sciences Research Counc':'Biotechnology and Biological Sciences Research Council',
'Economic & Social Research Council':'Economic and Social Research Council',
'Engineering & Physical Sciences Research Council':'Engineering and Physical Sciences Research Council',
'Guts UK Charity':'Guts UK',
'Human Frontier Science Program Organization':'International Human Frontier Science Program Organization',
'James S McDonnell Foundation':'James S. McDonnell Foundation',
'National Centre for the Replacement, Refinement and Reduction of Animals in research (NC3RS)':'National Centre for the Replacement Refinement and Reduction of Animals in Research',
'National Centre for the Replacement, Refinement and Reduction of Animals in Research (NC3Rs)':'National Centre for the Replacement Refinement and Reduction of Animals in Research',
'NIHR':'National Institute for Health and Care Research',
'Volkswagen-Stiftung':'Volkswagen Foundation'
}


# def tidyfunder_dim(funder):
#     if funder:
#         for key in funderdict_dim:
#             if key == funder:
#                 funder = funderdict_dim[key]
#         return funder
        
def tidyfunder(funder_name):
    if funder_name:
        for key in funderdict:
            if key.lower() == funder_name.lower():
                funder_name = funderdict[key]
        return funder_name
        
#         
# def tidyfunder(funder_name):
#     if funder_name:
#         for old,new in funderdict:
#             if key == funder_name:
#                 funder_name = funder_name.replace(old,new)
#         return funder_name
# 
# def tidyfunder(funder_name):
#     for old,new in funderdict.items():
#           funder_name = funder_name.replace(old,new)
#           return funder_name




open('apilogs/importlog.csv', 'w').close()

with open('apidata/written_data.csv', mode='w') as f:
    log_writer = csv.writer(f, delimiter=',', quotechar='"', quoting=csv.QUOTE_MINIMAL)

    log_writer.writerow(['grantid','propid','funderref','fundername','instref','startdate','enddate','granttitle'])
    
    
with open('../../input/se_grants_sql.csv') as csvfile:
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
        
        grant_id = propid = inst_ref = funder_ref = grant_title = funder_name = start_date = end_date = start_obj = start_d = start_m = start_y = end_obj = end_d = end_m = end_y = None


        grant_id = row[0]
        propid = row[1]
        inst_ref = row[4]
        funder_ref = row[2]
        grant_title = row[7]
        funder_name = row[3]
        start_date = row[5]
        if start_date:
#             start_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
            start_obj = datetime.strptime(start_date, '%d/%m/%Y').date()
    #         , '%d/%m/%Y').date()
            start_d = start_obj.strftime("%d")
            start_m = start_obj.strftime("%m")
            start_y = start_obj.strftime("%Y")
        end_date = row[6]
        if end_date:
#             end_obj = datetime.strptime(end_date, '%Y-%m-%d').date()
            end_obj = datetime.strptime(end_date, '%d/%m/%Y').date()
            end_d = end_obj.strftime("%d")
            end_m = end_obj.strftime("%m")
            end_y = end_obj.strftime("%Y")
            
        funder_name = tidyfunder(funder_name)
          
          
 #        funder_ref = funder_ref.replace('Biotechnology & Biological Sciences Research Council','Biotechnology and Biological Sciences Research Council')
#         funder_ref = funder_ref.replace('Economic & Social Research Council','Biotechnology and Biological Sciences Research Council')
#         funder_ref = funder_ref.replace('Engineering & Physical Sciences Research Council','Engineering and Physical Sciences Research Council')

        root = ET.Element('import-record', {'type-id': '1', 'xmlns': 'http://www.symplectic.co.uk/publications/api'})
        # root = ET.Element('import record')
        # or root.set('xmlns', 'http://www.symplectic.co.uk/publications/api')
        # or root.set('type-id', '1')
        # root.attrib['type-id']='1'
        # root.attrib['xmlns']='http://www.symplectic.co.uk/publications/api'

        native = ET.SubElement(root, 'native')


        instref = ET.SubElement(native, 'field', name='institution-reference')
        text = ET.SubElement(instref, 'text')
        text.text = inst_ref
       
        funderref = ET.SubElement(native, 'field', name='funder-reference')
        text = ET.SubElement(funderref, 'text')
        text.text = funder_ref

        title = ET.SubElement(native, 'field', name='title')
        text = ET.SubElement(title, 'text')
        text.text = grant_title

        fundername = ET.SubElement(native, 'field', name='funder-name')
        text = ET.SubElement(fundername, 'text')
        text.text = funder_name

        field = ET.SubElement (native, 'field', name='start-date')
        date = ET.SubElement (field, 'date')
        startday = ET.SubElement (date, 'day')
        startday.text = start_d
        startmonth = ET.SubElement (date, 'month')
        startmonth.text = start_m
        startyear = ET.SubElement (date, 'year')
        startyear.text = start_y

        field = ET.SubElement (native, 'field', name='end-date')
        date = ET.SubElement (field, 'date')
        endday = ET.SubElement (date, 'day')
        endday.text = end_d
        endmonth = ET.SubElement (date, 'month')
        endmonth.text = end_m
        endyear = ET.SubElement (date, 'year')
        endyear.text = end_y
        
        
        with open('apidata/written_data.csv', mode='a',encoding = 'utf-8') as f:
                log_writer = csv.writer(f, delimiter=',', quotechar='"', quoting=csv.QUOTE_MINIMAL)

                log_writer.writerow([grant_id,propid,funder_ref,funder_name,inst_ref,start_date,end_date,grant_title])
#                 print(grant_id,propid,funder_ref,funder_name,inst_ref,start_date,end_date,grant_title)
# 
#         tree = ET.ElementTree(root)

#         tree.write('test.xml', xml_declaration=True, encoding='utf-8')
#         tree.write('test.xml', encoding='utf-8')

        # tree = ET.tostring(root).decode()
        data = ET.tostring(root, encoding='utf-8').decode()
#         data = tree

#         with open('test.xml', 'r', encoding='Latin-1') as myfile:
#             data = myfile.read()

        print(data)
        
        
        
        data = data.encode(encoding='utf-8')
        headers = {'content-type': 'text/xml'}
        r = requests.put(url + 'grant/records/source-3/' + propid,auth=HTTPBasicAuth('Davetest', 'symplectic04'), data=data, headers=headers)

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
            # print(r.text)
            
       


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
shutil.copy('../../input/se_grants_sql.csv', 'apidata/se_grants_sql' + time.strftime('%Y%m%d_%H-%M-%S') + '.csv')

#16 Nov 17 aded resp codes count and url choice