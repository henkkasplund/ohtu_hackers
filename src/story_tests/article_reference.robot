*** Settings ***
Resource         resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Application

*** Test Cases ***
Article Reference Can Be Submitted
    Go To  ${HOME_URL}/add_reference
    Select Options By  id=reference_type_name  label  Artikkeli
    Click  button >> text=Valitse

    Fill Text  id=citation_key  CBH91
    Select Options By    select#tag_name    label    Gradu
    Fill Text  id=author  Allan Collins and John Seely Brown and Ann Holum
    Fill Text  id=title  Cognitive apprenticeship: making thinking visible
    Fill Text  id=journal  American Educator
    Fill Text  id=year  1991
    Fill Text  id=volume  6
    Fill Text  id=pages  38--46

    Click  button >> text=Tallenna artikkeli
    Get Url  ==  ${HOME_URL}/

    Get Text  tbody tr  *=  CBH91
    Get Text  tbody tr  *=  American Educator
    Get Text  tbody tr  *=  Artikkeli

    Click  text=CBH91
    Get Text  body  *=  Cognitive apprenticeship: making thinking visible
    Get Text  pre  *=  @article{CBH91,
    Get Text  pre  *=  volume = {6}
    Get Text  pre  *=  pages = {38--46}

Article Reference Can Be Submitted Without Optional Fields
    Add Article Reference
    Get Url  ==  ${HOME_URL}/
    Get Text  tbody tr  *=  CBH91

    Click  text=CBH91
    Get Text  tbody tr  *=  American Educator

    ${bibtex}=  Get Text  pre
    Should Not Contain  ${bibtex}  volume =
    Should Not Contain  ${bibtex}  pages =

Article Reference Can Be Edited
    Add Article Reference
    Click  text=CBH91
    Click  button >> text=Muokkaa

    Fill Text  id=volume  6
    Fill Text  id=pages  38--46

    Click  button >> text=Muokkaa artikkeli
    Get Title  ==  Viitteen tiedot
    Get Text  pre  *=  volume = {6}
    Get Text  pre  *=  pages = {38--46}

Article Reference With Blank Title Is Rejected
    Add Article Reference  title=${SPACE}
    Get Text  body  *=  pakollisia

Article Reference With Zero Year Is Rejected
    Add Article Reference  year=0000
    Get Text  body  *=  Vuoden täytyy olla kokonaisluku väliltä

Article Reference With Existing Key Is Rejected
    Add Article Reference
    Get Url  ==  ${HOME_URL}/

    Add Article Reference  title=Toinen artikkeli
    Get Text  body  *=  Viiteavain 'CBH91' on jo käytössä!

    Go To  ${HOME_URL}/
    Get Element Count  tbody tr  ==  1
    Click  text=CBH91
    Get Text  pre  *=  title = {Cognitive apprenticeship: making thinking visible}

*** Keywords ***
Add Article Reference
    [Arguments]  ${title}=Cognitive apprenticeship: making thinking visible  ${year}=1991
    Go To  ${HOME_URL}/add_reference
    Select Options By  id=reference_type_name  label  Artikkeli
    Click  button >> text=Valitse

    Fill Text  id=citation_key  CBH91
    Select Options By  select#tag_name  label  Gradu
    Fill Text  id=author  Allan Collins and John Seely Brown and Ann Holum
    Fill Text  id=title  ${title}
    Fill Text  id=journal  American Educator
    Fill Text  id=year  ${year}

    Click  button >> text=Tallenna artikkeli
