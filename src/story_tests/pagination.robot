*** Settings ***
Resource         resource.robot
Suite Setup      Prepare Pagination Tests
Suite Teardown   Close Browser

*** Test Cases ***
Reference List Can Be Browsed Forward And Backward
    Go To    ${HOME_URL}/
    Get Element Count    tbody tr    ==    20
    Get Text    nav[aria-label="Sivutus"]    *=    Sivu 1 / 2
    Get Text    tbody tr:first-child    *=    Martin2017
    Get Text    tbody tr:last-child    *=    Martin2008v4
    Get Element Count    nav[aria-label="Sivutus"] >> text=Edellinen    ==    0

    Click    nav[aria-label="Sivutus"] >> text=Seuraava
    Get Url    ==    ${HOME_URL}/?page=2
    Get Element Count    tbody tr    ==    3
    Get Text    tbody tr:last-child    *=    Martin2008v1
    Get Text    nav[aria-label="Sivutus"]    *=    Sivu 2 / 2
    Get Element Count    nav[aria-label="Sivutus"] >> text=Seuraava    ==    0

    Click    nav[aria-label="Sivutus"] >> text=Edellinen
    Get Url    ==    ${HOME_URL}/?page=1
    Get Element Count    tbody tr    ==    20
    Get Text    tbody tr:first-child    *=    Martin2017

Bibtex List Can Be Browsed Forward And Backward
    Go To    ${HOME_URL}/download
    Get Element Count    pre    ==    20
    Get Text    nav[aria-label="Sivutus"]    *=    Sivu 1 / 2
    Get Element Count    nav[aria-label="Sivutus"] >> text=Edellinen    ==    0

    Click    nav[aria-label="Sivutus"] >> text=Seuraava
    Get Url    ==    ${HOME_URL}/download?page=2
    Get Element Count    pre    ==    3
    Get Text    pre:last-of-type    *=    @book{Martin2008v1,
    Get Text    nav[aria-label="Sivutus"]    *=    Sivu 2 / 2
    Get Element Count    nav[aria-label="Sivutus"] >> text=Seuraava    ==    0

    Click    nav[aria-label="Sivutus"] >> text=Edellinen
    Get Url    ==    ${HOME_URL}/download?page=1
    Get Element Count    pre    ==    20

Tag Filter Is Preserved When Browsing Bibtex
    Go To    ${HOME_URL}/download
    Select Options By    id=tag    label    Gradu
    Click    button >> text=Suodata
    Get Element Count    pre    ==    20
    Get Text    nav[aria-label="Sivutus"]    *=    Sivu 1 / 2

    Click    nav[aria-label="Sivutus"] >> text=Seuraava
    Get Property    id=tag    value    ==    Gradu
    Get Element Count    pre    ==    1
    Get Text    pre    *=    @book{Martin2008v1,
    Get Text    nav[aria-label="Sivutus"]    *=    Sivu 2 / 2

Search And Year Filters Are Preserved When Browsing References"
    Go To    ${HOME_URL}/
    Fill Text    id=q    Robert Martin
    Fill Text    id=year_from    2000
    Fill Text    id=year_to    2010
    Click    button >> text=Hae
    Get Element Count    tbody tr    ==    20
    Get Text    nav[aria-label="Sivutus"]    *=    Sivu 1 / 2

    Click    nav[aria-label="Sivutus"] >> text=Seuraava
    Get Property    id=q    value    ==    Robert Martin
    Get Property    id=year_from    value    ==    2000
    Get Property    id=year_to    value    ==    2010
    Get Element Count    tbody tr    ==    1
    Get Text    tbody tr    *=    Martin2008v1
    Get Text    nav[aria-label="Sivutus"]    *=    Sivu 2 / 2

*** Keywords ***
Prepare Pagination Tests
    Open And Configure Browser
    Reset Application
    Add Tag    Other
    FOR    ${number}    IN RANGE    1    22
        Add Book For Pagination    Martin2008v${number}    Clean Code, osa ${number}
    END
    Add Book For Pagination    Bloch2008    Effective Java    Joshua Bloch    2008    Other
    Add Book For Pagination    Martin2017    Clean Architecture    Robert Martin    2017    Other

Add Book For Pagination
    [Arguments]    ${key}    ${title}    ${author}=Robert Martin    ${year}=2008    ${tag}=Gradu
    Go To    ${HOME_URL}/add_reference
    Choose Reference Tag    ${tag}
    Select Options By    id=reference_type_name    label    Kirja
    Click    button >> text=Valitse
    Fill Text    id=citation_key    ${key}
    Fill Text    id=author    ${author}
    Fill Text    id=title    ${title}
    Fill Text    id=year    ${year}
    Fill Text    id=publisher    Prentice Hall
    Click    button >> text=Tallenna kirja
    Get Url    ==    ${HOME_URL}/
