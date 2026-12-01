*** Settings ***
Resource         resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Application

*** Test Cases ***
Download Page Can Filter References By Tag
    Add Tag    Other
    Add Book Reference    Martin09    Clean Code    Gradu
    Add Book Reference    Other08    Clean Architecture    Other

    Go To    ${HOME_URL}/download
    Get Element Count    pre    ==    2
    Get Text    body    *=    @book{Martin09,
    Get Text    body    *=    @book{Other08,

    Select Options By    id=tag    label    Other
    Click    button >> text=Suodata

    Get Url    ==    ${HOME_URL}/download?tag=Other
    Get Element Count    pre    ==    1
    ${reference}=    Get Text    pre
    Should Contain    ${reference}    @book{Other08,
    Should Not Contain    ${reference}    @book{Martin09,
    Get Property    id=tag    value    ==    Other
    Get Attribute    a.btn    href    ==    /download/references.bib?tag=Other

*** Keywords ***
Add Book Reference
    [Arguments]    ${key}    ${title}    ${tag}
    Go To    ${HOME_URL}/add_reference
    Select Options By    id=reference_type_name    label    Kirja
    Click    button >> text=Valitse
    Fill Text    id=citation_key    ${key}
    Select Options By    id=tag_name    label    ${tag}
    Fill Text    id=author    Robert Martin
    Fill Text    id=title    ${title}
    Fill Text    id=year    2008
    Fill Text    id=publisher    Prentice Hall
    Click    button >> text=Tallenna kirja
