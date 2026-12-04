*** Settings ***
Resource         resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Application

*** Test Cases ***
Reference List Can Be Browsed Forward And Backward
    FOR    ${number}    IN RANGE    1    22
        Add Book For Pagination    Martin2008v${number}    Clean Code, osa ${number}
    END

    Go To    ${HOME_URL}/
    Get Element Count    tbody tr    ==    20
    Get Text    nav[aria-label="Sivutus"]    *=    Sivu 1 / 2
    Get Text    tbody tr:first-child    *=    Martin2008v21
    Get Text    tbody tr:last-child    *=    Martin2008v2
    Get Element Count    nav[aria-label="Sivutus"] >> text=Edellinen    ==    0

    Click    nav[aria-label="Sivutus"] >> text=Seuraava
    Get Url    ==    ${HOME_URL}/?page=2
    Get Element Count    tbody tr    ==    1
    Get Text    tbody tr    *=    Martin2008v1
    Get Text    nav[aria-label="Sivutus"]    *=    Sivu 2 / 2
    Get Element Count    nav[aria-label="Sivutus"] >> text=Seuraava    ==    0

    Click    nav[aria-label="Sivutus"] >> text=Edellinen
    Get Url    ==    ${HOME_URL}/?page=1
    Get Element Count    tbody tr    ==    20
    Get Text    tbody tr:first-child    *=    Martin2008v21

*** Keywords ***
Add Book For Pagination
    [Arguments]    ${key}    ${title}    ${author}=Robert Martin    ${year}=2008
    Go To    ${HOME_URL}/add_reference?reference_type_name=book
    Fill Text    id=citation_key    ${key}
    Select Options By    id=tag_name    label    Gradu
    Fill Text    id=author    ${author}
    Fill Text    id=title    ${title}
    Fill Text    id=year    ${year}
    Fill Text    id=publisher    Prentice Hall
    Click    button >> text=Tallenna kirja
    Get Url    ==    ${HOME_URL}/