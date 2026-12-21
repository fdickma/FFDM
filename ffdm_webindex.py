import requests
from bs4 import BeautifulSoup as bs
import urllib.request, urllib.parse, urllib.error
import ssl
import os
import time
import re
import subprocess
import shutil
import pandas as pd
from datetime import datetime
from datetime import date
from datetime import timedelta
from pathlib import Path
import ffdm_lib as fl

def clean_text(text):
    cleaned = re.sub(r'[^a-zA-Z0-9.,\s]', '', text)
    return cleaned

def set_directory():
    baseDir = os.path.abspath(os.path.dirname(__file__)) + '/'
    return baseDir + "indices/"

def set_time():
    return datetime.today().strftime('%Y-%m-%d-%H-') + str(int(int(datetime.today().strftime('%M')) / 5))

def get_filecheckdate(filename):
    tempdate = str(datetime.fromtimestamp(os.path.getmtime(filename)))
    datevar = datetime.strptime(tempdate[:16], "%Y-%m-%d %H:%M")
    return str(datevar.strftime('%Y-%m-%d-%H-')) + str(int(int(datevar.strftime('%M')) / 5))

def get_filedate(filename):
    if os.path.exists(filename):
    #return str(datetime.fromtimestamp(os.path.getmtime(filename)))[:16]
        return str(datetime.fromtimestamp(os.path.getmtime(filename)))
    else:
        return "0"

def set_date_filename():
    return set_directory() + 'index_data_' + set_time() + '.html'

def set_filename(filename):
    return set_directory() + filename

def retrieve_indices(current_file):

    update_required = False

    try:
        if not get_filecheckdate(current_file) == set_time():
            update_required = True
    except:
        pass

    if not os.path.exists(current_file):
        update_required = True

    print(update_required)

    if update_required:

        print("Retrieving web indices...")
        url = 'https://www.tagesschau.de/wirtschaft/boersenkurse/us78378x1072-204422784/'
        header = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.85 Safari/537.36',
        }

        session = requests.Session()
        r = session.get(url, headers=header, timeout=10)

        entries = [["DOW", "https://www.tagesschau.de/wirtschaft/boersenkurse/us2605661048-204422781/"],
                ["S&P", "https://www.tagesschau.de/wirtschaft/boersenkurse/us78378x1072-204422784/"],
                ["NASDAQ", "https://www.tagesschau.de/wirtschaft/boersenkurse/us6311011026-204423262/"],
                ["DAX", "https://www.tagesschau.de/wirtschaft/boersenkurse/dax-index-846900/"],
                ["TECDAX", "https://www.tagesschau.de/wirtschaft/boersenkurse/tecdax-index-720327/"],
                ["SMI", "https://www.tagesschau.de/wirtschaft/boersenkurse/ch0009980894-204422785/"]]

        indices_list = []

        Path.touch(current_file, exist_ok=True)
        ind_date = get_filedate(current_file)

        for entry in entries:
            webheader = "'User-Agent:Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:127.0) Gecko/20100101 Firefox/122.0'"
            Browser = "w3m -header " + webheader + " -no-cookie -dump "
            proc = subprocess.Popen(Browser + entry[1], shell=True, text=True,\
                                    stdout=subprocess.PIPE)
            try:
                outs, errs = proc.communicate(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                outs, errs = proc.communicate()
            if outs == None:
                return 0
            # In case of no input set the input to 0
            try:
                temp_number = str(re.findall(r'([\d,\.]+.*PKT)',outs)[0])
            except:
                temp_number = "0"
            temp_number = str(re.findall(r'([\d,\.]+)',temp_number)[0])
            #print("Input:", temp_number)

            val = 0

            # Define RegEx check for EU and US financial numbers
            us_number = re.compile(r'\d{1,3}(,\d{3})+(\.\d{1,4})')
            eu_number = re.compile(r'\d{1,3}(.\d{3})+(\,\d{1,4})')
            us_test = us_number.match(temp_number)
            eu_test = eu_number.match(temp_number)
            # Check if the given number is of US, EU or other format
            if us_test:
                print("US-Number:", us_test.group(0))
                clean = us_test.group(0).replace(',', '').rstrip('\n')
            elif eu_test:
                print("EU-Number:", eu_test.group(0))
                clean = eu_test.group(0).replace('.', '').replace(',', '.').rstrip('\n')
            else:
                clean = outs.replace('.', '').replace(',', '.').rstrip('\n')
            # Common cleaning of the financial number
            clean = clean.lstrip()
            # Check the string number for a two digit floating value
            p1 = re.compile(r'[A-Z]|[a-z]([\d]+\.\d{1,4})')
            m1 = p1.match(clean)
            # If the string contains a floating value after a single character
            # return it as float value
            if m1:
                val = m1.group(1)
            # Filter a float value with 2 to 4 decimals
            p2 = re.compile(r'([\d]+\.\d{1,4})')
            m2 = p2.match(clean)
            if m2:
                # Use the library function to convert the value
                val = fl.check_float(m2.group(1))

            indices_list.append([entry[0], val, ind_date])

        print("Indices:", indices_list)

        return pd.DataFrame(indices_list, columns=["ind_title", "ind_num", "ind_date"])


        #html = urllib.request.urlopen(url, context=ctx).read()

        #soup = bs(html, 'html.parser')

        #print("Status", r.status_code)
        #if r.status_code == 200:
            #soup = bs(r.content, 'html.parser')
            #print(soup)

            #webheader = "'User-Agent:Mozilla/5.0 (X11; Linux x86_64; rv:151.0) Gecko/20100101 Firefox/151.0'"
            #Browser = "w3m -header " + webheader + " -no-cookie -dump "
            #URL = "https://de.marketscreener.com/boerse/indizes/"
            #proc = subprocess.Popen(Browser + URL, shell=True, text=True,\
            #                        stdout=subprocess.PIPE)
            #try:
            #    outs, errs = proc.communicate(timeout=10)
            #except subprocess.TimeoutExpired:
            #    proc.kill()
            #    outs, errs = proc.communicate()

        #    with open(current_file, "w") as file:
        #            file.write(str(r.content).replace('\\n', ''))

        return True

    else:

        return False

def convert_indices_bs(filename, idx_date):

    if idx_date == "0":
        retrieve_indices(filename)

    with open(filename, 'r', encoding="utf8") as file:
        html_file = file.read()

    soup = bs(html_file, 'html.parser')

    idx_data = []
    name_dat = []
    #idx_divs = soup.find_all('div', {'class' : "quotation_table"})
    idx_divs = soup.find_all('div', {'class' : "card-content table-responsive"})
    #print(idx_divs)
    iteration = 0
    ind_name = soup.find_all('a', {'class' : "link link--blue"})
    #print(ind_name)
    for i in ind_name:
        if i:
            data = clean_text(i.text).strip()
            name = data.split("        ")
            name_dat.append(name[0])

    idx_list =['DAX', 'SMI', 'TECDAX', 'NASDAQ', 'DOW', 'S&P']

    for item in idx_divs:
        #print(item)
        #x = item.find_all('a', {'class' : "last c-inline h-100 last--no-pad px-5"})
        x = item.find_all(class_ = "last c-inline h-100 last--no-pad px-5")
        #x = item.find_all('a', {'class' : "link link--blue"})
        for y in x:
            #print(y)
            if y:
                data = clean_text(y.text).strip()
                row = data.split("        ")
                #print(row)
                if len(row) > 0:
                    curr_name = name_dat[iteration]
                    if str(curr_name) == "INDUSTRIAL":
                        curr_name = "Dow"
                    if str(curr_name) == "DOW":
                        curr_name = "Dow"
                    if str(curr_name) == "DOW JONES INDUSTRIAL":
                        curr_name = "Dow"
                    if str(curr_name) == "SP 500":
                        curr_name = "S&P"
                    if str(curr_name) == "NASDAQ 100":
                        curr_name = "NASDAQ"

                    if curr_name.lower() in (item.lower() for item in idx_list):
                        row.insert(0, curr_name)
                        row.append(idx_date)
                        if len(str(row[1])) > 0:
                            row[1] = float(row[1].replace(".", "").replace(",", "."))
                        else:
                            row[1] = float( "0")
                        #print(row)
                        idx_data.append(row)
                    iteration += 1

    print(idx_data)
    return pd.DataFrame(idx_data, columns=["ind_title", "ind_num", "ind_date"])

def convert_indices(filename, idx_date):
    cmd = "cat " + filename + " | grep -A 24 Name | grep PTS"

    proc = subprocess.Popen(cmd, shell=True, text=True,\
                            stdout=subprocess.PIPE)
    try:
        outs, errs = proc.communicate(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
        outs, errs = proc.communicate()

    outs = outs.replace('Index','').splitlines()
    #print(outs)
    idx_data = []

    idx_list =['DAX', 'SMI', 'TECDAX', 'NASDAQ', 'DOW', 'S&P']

    for o in outs:
        if o.split()[0].lower() in (item.lower() for item in idx_list):
        #if o[:3] != 'CAC' and o[1:5] != "Euro" and o[1:6] != "INDEX":
            row = o.split('PTS', 1)[0].split()
            if len(row) > 2:
                del row[1]
            row.append(idx_date)
            row[1] = re.sub(r'[^\d,]', '', row[1])
            if len(str(row[1])) > 0:
                row[1] = float(row[1].replace(",", "."))
            else:
                del row[1]
                row[1] = re.sub(r'[^\d,]', '', row[1])
                row[1] = float(row[1].replace(",", "."))

            if str(row[0]) == "INDUSTRIAL":
                row[0] = "Dow"
            if str(row[0]) == "DOW":
                row[0] = "Dow"

            idx_data.append(row)
    
    print(idx_data)
    return pd.DataFrame(idx_data, columns=["ind_title", "ind_num", "ind_date"])

def get_indices():

    current_file = set_filename('index_data.html')
    datafile = set_directory() + "indices.csv"
    today = date.today()
    last_update = pd.DataFrame()

    if os.path.exists(datafile):
        indDF = pd.read_csv(datafile, sep=';')
        indDF['ind_date'] = pd.to_datetime(indDF['ind_date'])
        print(indDF)
        last_update = indDF[indDF['ind_date'].dt.strftime('%Y-%m-%d').between(str(today), str(today))] 
   
    weekday_num = date.today().weekday()
    
    if weekday_num < 5 or len(last_update) < 1:
        current_ind = retrieve_indices(current_file)
        new = True
    else:
        new = False

    if new == True:
        if os.path.exists(datafile):
            indDF = pd.read_csv(datafile, sep=';')
            try:
                if len(current_ind) > 0:
                    indDF = pd.concat([indDF, current_ind])
            except:
                pass
            indDF.to_csv(datafile, sep=';', index=False) 
        else:
            indDF = current_ind
            indDF.to_csv(datafile, sep=';', index=False) 
    else:
        if os.path.exists(datafile):
            indDF = pd.read_csv(datafile, sep=';')
        else:
            indDF = current_ind
            indDF.to_csv(datafile, sep=';', index=False) 

    indDF['ind_date'] = pd.to_datetime(indDF['ind_date'])
    prev_date = indDF['ind_date'].drop_duplicates().nlargest(2).iloc[-1]
    prev_ind = indDF[indDF['ind_date'] == prev_date].copy()

    yesterday = today - timedelta(days = 1)
    lastyear = today - timedelta(days = 365)

    past_df = indDF[indDF['ind_date'].dt.strftime('%Y-%m-%d').between(str(lastyear), str(yesterday))] 
    prev_ind = past_df[past_df['ind_date'] == past_df['ind_date'].max()].copy()
    if len(prev_ind) < 1:
        today_df = indDF[indDF['ind_date'].dt.strftime('%Y-%m-%d').between(str(today), str(today))] 
        prev_ind = today_df[today_df['ind_date'] == today_df['ind_date'].min()].copy()

    current_ind = indDF[indDF['ind_date'] == indDF['ind_date'].max()].copy()
    if len(prev_ind) > 0:
        try:
            current_ind['prev_num'] = prev_ind['ind_num'].values

            current_ind['ind_diff'] = round((current_ind['ind_num'] - \
                current_ind['prev_num']) / current_ind['prev_num'] * 100, 2)
        except:
            current_ind['ind_diff'] = 0
    else:
        current_ind['ind_diff'] = 0

    current_ind['ind_date'] = current_ind['ind_date'].map(str)
    
    print(prev_ind)
    print()
    print(current_ind)

    return current_ind

get_indices()
#current_file = set_filename('index_data.html')
#print(convert_indices_bs(current_file, get_filedate(current_file)))
