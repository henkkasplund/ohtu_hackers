*** Settings ***
Resource         resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Application

*** Test Cases ***
Online Reference Can Be Saved And Listed
    Add Online Reference
    Get Url    ==    ${HOME_URL}/
    Get Text    tbody tr    *=    Web2024
    Get Text    tbody tr    *=    Ada Lovelace
    Get Text    tbody tr    *=    Notes on computing
    Get Text    tbody tr    *=    2024

Online Reference URL Is Clickable In The List And Details
    Add Online Reference
    Get Attribute    tbody tr a[href="https://example.com/notes"]    href    ==    https://example.com/notes

    Click    text=Web2024
    Get Attribute    tbody tr a[href="https://example.com/notes"]    href    ==    https://example.com/notes

Online Reference With Missing Key Is Rejected
    Reject Online Reference With Missing Field    citation_key

Online Reference With Missing Author Is Rejected
    Reject Online Reference With Missing Field    author

Online Reference With Missing Title Is Rejected
    Reject Online Reference With Missing Field    title

Online Reference With Missing Year Is Rejected
    Reject Online Reference With Missing Field    year

Online Reference With Missing URL Is Rejected
    Reject Online Reference With Missing Field    url

Online Reference With Missing URL Date Is Rejected
    Reject Online Reference With Missing Field    urldate

Online Reference With Zero Year Is Rejected
    Open Online Reference Form
    Fill Online Reference Form
    Fill Text    id=year    0000
    Submit Online Reference
    Get Text    body    *=    Vuoden täytyy olla kokonaisluku väliltä

Online Reference With Negative Year Is Rejected
    Reject Online Reference With Invalid Year    -1

Online Reference With Non-Integer Year Is Rejected
    Reject Online Reference With Invalid Year    2024.5

Online Reference With Existing Key Is Rejected
    Add Online Reference
    Get Url    ==    ${HOME_URL}/

    Add Online Reference
    Get Text    body    *=    Viiteavain 'Web2024' on jo käytössä!

    Go To    ${HOME_URL}/
    Get Element Count    tbody tr    ==    1
    Get Text    tbody tr    *=    Web2024

*** Keywords ***
Add Online Reference
    Open Online Reference Form
    Fill Online Reference Form
    Submit Online Reference

Open Online Reference Form
    Go To    ${HOME_URL}/add_reference
    Select Options By    id=reference_type_name    value    online
    Click    button >> text=Valitse

Fill Online Reference Form
    Fill Text    id=citation_key    Web2024
    Select Options By    id=tag_name    label    Gradu
    Fill Text    id=author    Ada Lovelace
    Fill Text    id=title    Notes on computing
    Fill Text    id=year    2024
    Fill Text    id=url    https://example.com/notes
    Fill Text    id=urldate    2024-12-01

Submit Online Reference
    Click    form[action="/add_reference"][method="POST"] button[type="submit"]

Reject Online Reference With Missing Field
    [Arguments]    ${field}
    Open Online Reference Form
    Fill Online Reference Form
    Fill Text    id=${field}    ${EMPTY}
    Submit Online Reference
    ${validation_message}=    Get Property    id=${field}    validationMessage
    Should Not Be Empty    ${validation_message}

Reject Online Reference With Invalid Year
    [Arguments]    ${year}
    Open Online Reference Form
    Fill Online Reference Form
    Fill Text    id=year    ${year}
    Submit Online Reference
    ${validation_message}=    Get Property    id=year    validationMessage
    Should Not Be Empty    ${validation_message}
