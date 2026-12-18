import shutil
import xml.etree.ElementTree as ET
import csv
import requests
from requests.auth import HTTPBasicAuth
import time

#FIRSTLY, SET TO USE PROD OR QA ENDPOINT
# url = 'https://qa.oxris.ox.ac.uk:8091/secure-api/v5.5/'
url = 'https://oxris.ox.ac.uk:8091/secure-api/v6.13/' 

source = input('Input R12 or RF to indicate source:')

agree = input('You have selected ' + source + ', are you sure? (y/n)')

if agree.lower() == 'y':
	open('apilogs/importlog.csv', 'w').close()
	with open('importuserlinks.csv') as csvfile:
		# counter for number of records
		x = 0
		# counters for API response code
		count200 = 0
		count201 = 0
		count400 = 0
		count404 = 0

		print('Row no.', 'Resp code', 'Prop ID','Username')

		readCSV = csv.reader(csvfile, delimiter=',')
		next(readCSV)
		for row in readCSV:
			x=x+1
			root = ET.Element('import-relationship')
			root.set('xmlns', 'http://www.symplectic.co.uk/publications/api')
		
			if source.lower() == 'r12':
				to_obj = ET.SubElement(root, "to-object")
				to_obj.text = 'user(username-' + row[6] + ')'
				from_obj = ET.SubElement(root, "from-object")
		#         from_obj.text = 'grant(source-dimensions-grants,pid-' + row[3] + ')'
				from_obj.text = 'grant(' + row[2] + ')'
				type = ET.SubElement(root, 'type-id')
				type.text = '17'

		
			elif source.lower() == 'rf':
				from_obj = ET.SubElement(root, "from-object")
				from_obj.text = 'user(username-' + row[4] + ')'
				to_obj = ET.SubElement(root, "to-object")
				to_obj.text = 'grant(' + row[2] + ')'
				type = ET.SubElement(root, 'type-id')
				type.text = '43'
			


		
		
			data = ET.tostring(root).decode()
	#         data = ET.tostring(root, encoding='utf8').decode()
			headers = {'content-type': 'text/xml'}
			r = requests.post(url + 'relationships', auth=HTTPBasicAuth('Davetest', 'Symplectic04'), data = data, headers = headers)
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
			with open('apilogs/importlog.csv','a', encoding = 'utf-8') as f:
			#logdata = row[0] + r.status_code+ r.text
				f.write(row[2] + ',' + row[4] + ',' + str(r.status_code)+  "\n" )
				print(x, r.status_code, row[2], row[4])


			#if r.status_code == 200:
				#with open('../GrantsProj2/input/grantsSE_QA.xml', 'w', encoding='utf-8') as f:
					#f.write(r.text)


	#total number of calls made
	print('Total rows:',x)
	#count of each response code
	print('Count of response codes:')
	print('200:', count200)
	print('201:', count201)
	print('400:', count400)
	print('404:', count404)

			#IF RF IMPORT, CHANGE TYPE ABOVE FROM 43 to ???

	# if url == 'https://oxris.ox.ac.uk:8091/secure-api/v5.5/':
	shutil.copy('apilogs/importlog.csv', 'apilogs/importlog' + source + time.strftime('%Y%m%d_%H-%M-%S') + '.csv')
	shutil.copy('importuserlinks.csv', 'apidata/importuserlinks' + source + time.strftime('%Y%m%d_%H-%M-%S') + '.csv')

	#16 Nov 17 aded resp codes count and url choice
	
else:
    print('as you have indicated you are not sure, please rerun script')