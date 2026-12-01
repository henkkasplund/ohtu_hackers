*** Settings ***
Resource         resource.robot
Library          OperatingSystem
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Application

*** Test Cases ***
Download Page Has Button For BibTeX File
    Add Book  Martin09  Clean Code
    Go To  ${HOME_URL}/download
    Get Attribute  text=Lataa BibTeX-tiedosto  href  ==  /download/references.bib

Downloaded File Is Named references.bib
    Add Book  Martin09  Clean Code
    Go To  ${HOME_URL}/download
    ${download}=  Promise To Wait For Download
    Click  text=Lataa BibTeX-tiedosto
    ${file}=  Wait For  ${download}
    Should Be Equal  ${file}[suggestedFilename]  references.bib

Downloaded File Contains All References With Their Types And Fields
    Add Book  Martin09  Clean Code
    Add Article  CBH91  Cognitive apprenticeship
    ${file}=  Download  ${HOME_URL}/download/references.bib
    ${content}=  Get File  ${file}[saveAs]
    Should Contain  ${content}  @book{Martin09,
    Should Contain  ${content}  publisher = {Prentice Hall}
    Should Contain  ${content}  @article{CBH91,
    Should Contain  ${content}  journal = {American Educator}
    Should Contain  ${content}  volume = {6}
    Should Contain  ${content}  pages = {38--46}

*** Keywords ***
Add Book
    [Arguments]  ${key}  ${title}
    Go To  ${HOME_URL}/add_reference
    Select Options By  id=reference_type_name  label  Kirja
    Click  button >> text=Valitse
    Fill Text  id=citation_key  ${key}
    Select Options By  select#tag_name  label  Gradu
    Fill Text  id=author  Robert Martin
    Fill Text  id=title  ${title}
    Fill Text  id=year  2008
    Fill Text  id=publisher  Prentice Hall
    Click  button >> text=Tallenna kirja

Add Article
    [Arguments]  ${key}  ${title}
    Go To  ${HOME_URL}/add_reference
    Select Options By  id=reference_type_name  label  Artikkeli
    Click  button >> text=Valitse
    Fill Text  id=citation_key  ${key}
    Select Options By  select#tag_name  label  Gradu
    Fill Text  id=author  Allan Collins
    Fill Text  id=title  ${title}
    Fill Text  id=journal  American Educator
    Fill Text  id=year  1991
    Fill Text  id=volume  6
    Fill Text  id=pages  38--46
    Click  button >> text=Tallenna artikkeli
