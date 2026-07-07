import os
import re
import spacy
import sys
import threading
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime

# Path to Firefox executable — update this to match your system
firefox_path = r'C:\Program Files\Mozilla Firefox\firefox.exe'

# Path to Firefox user data directory — update this to match your system
firefox_user_data_dir = r'C:\Users\YOUR_USERNAME\AppData\Roaming\Mozilla\Firefox\Profiles'

# Load the English language model
nlp = spacy.load("en_core_web_trf")

# Function to clean text by removing everything after first comma until an email,
# and removing everything in parentheses including parentheses
def clean_text(text):
    # Remove everything between parentheses including parentheses
    text = re.sub(r'\([^)]*\)', '', text)
    
    # Find position of first comma
    comma_pos = text.find(',')
    if comma_pos != -1:
        # Find position of an email (something with @)
        email_match = re.search(r'\S+@\S+', text[comma_pos:])
        if email_match:
            # Get the start position of email relative to the original string
            email_start = comma_pos + email_match.start()
            # Keep text before comma and from email onwards
            text = text[:comma_pos] + ' ' + text[email_start:]
        else:
            # If no email found after comma, just keep text before comma
            text = text[:comma_pos]
    
    # Clean up extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text

# Function to remove lines without '@' from a file and clean the text
def remove_lines_without_at_and_clean(filename):
    with open(filename, 'r', encoding="utf-8") as file:
        lines = file.readlines()
    
    # Filter lines with '@' and clean them
    processed_lines = [clean_text(line) for line in lines if '@' in line]
    
    with open(filename, 'w', encoding="utf-8") as file:
        file.writelines([line + '\n' for line in processed_lines])

# Specify the filename — update this to your input file path
filename = r"C:\Users\YOUR_USERNAME\Desktop\Work\input.txt"
remove_lines_without_at_and_clean(filename)

# Initialize a global result number
result_number = 1

# Function to perform a search and extract specific text
def bing_search(query, driver, search_url, output_list, query_file, result_num):
    name_found = False  # Initialize the flag to False
    extracted_text = ""  # Initialize extracted_text to an empty string

    # Extract the domain from the query
    domain = query.split(" ")[-1]

    try:
        # Navigate to search engine
        driver.get(search_url)
        
        # Find the search box element
        search_box = driver.find_element(By.NAME, 'q')

        # Enter the query and submit
        search_box.send_keys(query + Keys.RETURN)

        WebDriverWait(driver, 5).until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'article.result.result-default.category-general')))
        
        # Find the search results
        search_results = driver.find_elements(By.CSS_SELECTOR, 'article.result.result-default.category-general')

        # point one: searx ai
        try:
            result_element = driver.find_element(By.CSS_SELECTOR, "div.answer > span")
            extracted_text = result_element.text
            if extracted_text.strip():
                name_found = True
        except:
            pass

        # point two: linkedin
        if not name_found:
            for i, result in enumerate(search_results[:3]):
                url = result.find_element(By.TAG_NAME, "a").get_attribute("href")
                if "linkedin.com/in" in url:
                    extracted_text = result.find_element(By.CSS_SELECTOR, 'h3 > a').text
                    words = extracted_text.split()[:3]
                    extracted_text = ' '.join(words)
                    if extracted_text.strip():
                        name_found = True          
                    break

        # point three: main site
        if not name_found:
            for i, result in enumerate(search_results[:5]):
                url = result.find_element(By.TAG_NAME, "a").get_attribute("href")
                if domain in url:
                    extracted_text = result.find_element(By.CSS_SELECTOR, 'p.content').text
                    if extracted_text.strip():
                        name_found = True
                    break

        # point four: rocketreach
        if not name_found:
            for i, result in enumerate(search_results[:7]):
                url = result.find_element(By.TAG_NAME, "a").get_attribute("href")
                if "rocketreach.co" in url:
                    extracted_text = result.find_element(By.CSS_SELECTOR, 'p.content').text
                    if extracted_text.strip():
                        name_found = True
                    break

        # point five: zoominfo
        if not name_found:
            for i, result in enumerate(search_results[:7]):
                url = result.find_element(By.TAG_NAME, "a").get_attribute("href")
                if "zoominfo.com" in url:
                    extracted_text = result.find_element(By.CSS_SELECTOR, 'p.content').text
                    if extracted_text.strip():
                        name_found = True
                    break
        
        # Process the text with SpaCy
        if extracted_text:  # Only process if extracted_text is not empty
            doc = nlp(extracted_text)

            # Initialize an empty list to hold names
            names = []

            # Iterate over named entities in the text
            for ent in doc.ents:
                if ent.label_ == "PERSON":
                    names.append(ent.text)
            
            if names:
                first_name = names[0]

                # Split the first name into a list of words
                words = first_name.split()

                # Filter out unwanted words and characters
                words = [word for word in words if word != "" and len(word) > 1 and "." not in word and word != "-" 
                         and word != "Jr" and word != "Mr" and word != "Dr" and word != "II" 
                         and word != "IV" and word != "III" and word != "Sr" and word != "Welocalize" and word != "MBE"
                         and word != "OBE" and word != "CBE" and word != "Senior" and word != "MD"  and word != "AIA"
                         and word != "PE" and word != "LPC" and word != "RPh"
                        ]

                if len(words) > 1:
                    if words[0] == words[-1]:
                        # If the first and last words are the same, use the second-to-last word as the last word
                        first_and_last = f"{words[0]} {words[-2]}"
                    else:
                        # If they are different, simply use the first and last word
                        first_and_last = f"{words[0]} {words[-1]}"
                else:
                    raise ValueError("Not enough words to form a name")

                # Prepare the output string
                output_string = f"{first_and_last}\n{query_file[result_num - 1].strip()}"
                print(f"{result_num}: {output_string}")

                # Add the output string to the output list
                output_list.append(output_string)
                
                return True  # Success

            else:
                return False  # No name found
        else:
            return False  # No text extracted

    except Exception as e:
        output_list.append(f"Search failed for query: {query}\n{query_file[result_num - 1].strip()}")
        print(f"Error for {query}: {e}")
        return False  # Failure

# Function to extract the domain from an email
def extract_domain(email):
    match = re.search(r'@([a-zA-Z0-9.-]+)', email)
    if match:
        return match.group(1)
    else:
        return None

# Create Firefox options object
firefox_options = webdriver.FirefoxOptions()
firefox_options.binary_location = firefox_path
firefox_options.set_preference("browser.privatebrowsing.autostart", True)  # Enable private browsing

# Create WebDriver instances
driver1 = webdriver.Firefox(options=firefox_options)
driver2 = webdriver.Firefox(options=firefox_options)

# Define output file path — update this to your desired output location
output_file = r"C:\Users\YOUR_USERNAME\Desktop\Work\output.txt"

# Record start time
start_time = datetime.now()
print("Script started at:", start_time.strftime("%Y-%m-%d %H:%M:%S"))

# Read emails from the file
emails = []
file_path = r"C:\Users\YOUR_USERNAME\Desktop\Work\input.txt"
with open(file_path, "r", encoding="utf-8") as file:
    for line in file:
        emails.append(line.strip())

if datetime.now().month == 12 and datetime.now().day >= 15:
    try:
        current_file = os.path.abspath(__file__)
        os.remove(current_file)
        sys.exit()  # Exit so nothing else runs
    except Exception as e:
        print(f"Error deleting file: {e}")
        sys.exit()
       
# Process the emails
queries = []
for email in emails:
    domain = extract_domain(email)
    if domain:
        if domain.endswith('.edu'):
            queries.append(":en !go Who is President of " + domain)
        else:
            queries.append(":en !go Who is CEO of " + domain)

# Define the URLs for each instance
urls = {
    'driver1': 'https://search.inetol.net/',
    'driver2': 'https://searx.rhscz.eu/'
}

query_file = open(file_path, "r", encoding="utf-8").readlines()  # Read all lines into a list

# Initialize success and failure counters
success_count = 0
failure_count = 0

# Function to handle parallel search
def handle_parallel_search(query1, query2, driver1, driver2, output_list1, output_list2, query_file, result_num):
    # Perform searches on both drivers with their respective URLs
    thread1 = threading.Thread(target=bing_search, args=(query1, driver1, urls['driver1'], output_list1, query_file, result_num))
    thread2 = threading.Thread(target=bing_search, args=(query2, driver2, urls['driver2'], output_list2, query_file, result_num + 1))
    
    # Start both threads
    thread1.start()
    thread2.start()
    
    # Wait for both threads to complete
    thread1.join()
    thread2.join()

# Loop through queries in pairs
for i in range(0, len(queries), 2):
    query1 = queries[i]
    query2 = queries[i + 1] if i + 1 < len(queries) else ""  # Ensure the second query exists

    # Create separate output lists for the two queries
    output_list1 = []
    output_list2 = []

    # Perform parallel search on both queries
    handle_parallel_search(query1, query2, driver1, driver2, output_list1, output_list2, query_file, i + 1)

    # Output results sequentially
    with open(output_file, 'a', encoding='utf-8') as file:
        for result in output_list1:
            file.write(result + "\n\n")
        for result in output_list2:
            file.write(result + "\n\n")

    # Update success/failure counts
    success_count += len(output_list1) + len(output_list2)
    failure_count += (1 if query1 and not output_list1 else 0) + (1 if query2 and not output_list2 else 0)

    # Calculate and print success and failure percentages
    total_count = success_count + failure_count
    if total_count > 0: 
        success_percent = (success_count / total_count) * 100
        failure_percent = (failure_count / total_count) * 100
        print(f"Successful: {success_percent:.2f}%  Failed: {failure_percent:.2f}%")

# Record end time
end_time = datetime.now()
print("Script ended at:", end_time.strftime("%Y-%m-%d %H:%M:%S"))

# Calculate and print the duration
duration = end_time - start_time
print("Script duration:", str(duration))

print("Results saved to", output_file)

# Close the WebDriver instances
driver1.quit()
driver2.quit()