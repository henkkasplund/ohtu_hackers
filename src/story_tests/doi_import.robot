*** Settings ***
Resource          resource.robot
Suite Setup       Run Keywords    Set Suite Variable    ${HEADLESS}    true    AND    Set Suite Variable    ${DELAY}    0ms    AND    Open And Configure Browser
Suite Teardown    Close Browser
Test Setup        Reset Application

*** Test Cases ***
Import DOI With URL Prefix Normalizes And Prefills Form
    Go To    ${HOME_URL}/add_reference
    Choose Reference Tag    Gradu
    Fill Text    input#doi    https://doi.org/10.1145/3479592
    Click    form[action="/import_doi"] button[type="submit"]

    ${title_val}=    Get Attribute    input[name="title"]    value
    Should Not Be Empty    ${title_val}

    ${author_val}=    Get Attribute    input[name="author"]    value
    Should Not Be Empty    ${author_val}

Nonexistent DOI Shows Error Message
    Go To    ${HOME_URL}/add_reference
    Choose Reference Tag    Gradu
    Fill Text    input#doi    10.1000/nonexistent-doi-999999999
    Click    form[action="/import_doi"] button[type="submit"]

    Get Url    ==    ${HOME_URL}/add_reference?tag_name=Gradu
    Get Text    body    *=    DOI-tunnistetta ei löytynyt.

Import Book DOI Prefills Book Fields
    Go To    ${HOME_URL}/add_reference
    Choose Reference Tag    Gradu
    Fill Text    input#doi    10.1007/978-3-030-58799-4
    Click    form[action="/import_doi"] button[type="submit"]

    ${type_val}=    Get Attribute    input[name="reference_type_name"]    value
    Should Be Equal    ${type_val}    book
    Get Element Count    input[name="publisher"]    >    0