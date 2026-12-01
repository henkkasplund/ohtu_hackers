*** Settings ***
Library           SeleniumLibrary
Library           RequestsLibrary
Suite Setup       Open Test Browser
Suite Teardown    Close Browser
Test Setup        Reset Application Database

*** Variables ***
${BASE_URL}       http://localhost:5001
${BROWSER}        headlesschrome

*** Test Cases ***
Search Citations By Partial Author Case-Insensitively
    Ensure Tag Exists    cs
    Ensure Tag Exists    latex
    Create Sample Book Citation    knuth1968    Donald E. Knuth    TAOCP Vol 1    1968    Addison-Wesley    cs
    Create Sample Book Citation    lamport1994    Leslie Lamport    LaTeX Guide    1994    Addison-Wesley    latex

    Go To    ${BASE_URL}/
    Input Text    name=author    knuth
    Click Button    Hae

    Page Should Contain    TAOCP Vol 1
    Page Should Not Contain    LaTeX Guide

Search Citations By Exact Year
    Ensure Tag Exists    cs
    Ensure Tag Exists    alg
    Ensure Tag Exists    latex
    Create Sample Book Citation    knuth1968    Donald E. Knuth    TAOCP Vol 1    1968    Addison-Wesley    cs
    Create Sample Book Citation    dijkstra1968    Edsger Dijkstra    Go To Harmful    1968    ACM    alg
    Create Sample Book Citation    lamport1994    Leslie Lamport    LaTeX Guide    1994    Addison-Wesley    latex

    Go To    ${BASE_URL}/
    Input Text    name=year    1968
    Click Button    Hae

    Page Should Contain    TAOCP Vol 1
    Page Should Contain    Go To Harmful
    Page Should Not Contain    LaTeX Guide

Search Citations By Combined Author And Year
    Ensure Tag Exists    cs
    Ensure Tag Exists    latex
    Create Sample Book Citation    knuth1968    Donald E. Knuth    First Knuth    1968    Addison-Wesley    cs
    Create Sample Book Citation    knuth1973    Donald E. Knuth    Sorting Search    1973    Addison-Wesley    cs
    Create Sample Book Citation    lamport1973    Leslie Lamport    Early Lamport    1973    Addison-Wesley    latex

    Go To    ${BASE_URL}/
    Input Text    name=author    Knuth
    Input Text    name=year    1973
    Click Button    Hae

    Page Should Contain    Sorting Search
    Page Should Not Contain    First Knuth
    Page Should Not Contain    Early Lamport

Empty Search Returns All Citations
    Ensure Tag Exists    cs
    Ensure Tag Exists    latex
    Create Sample Book Citation    knuth1968    Donald E. Knuth    TAOCP Vol 1    1968    Addison-Wesley    cs
    Create Sample Book Citation    lamport1994    Leslie Lamport    LaTeX Guide    1994    Addison-Wesley    latex

    Go To    ${BASE_URL}/
    Click Button    Hae

    Page Should Contain    TAOCP Vol 1
    Page Should Contain    LaTeX Guide

Search With No Matching Results
    Ensure Tag Exists    cs
    Create Sample Book Citation    knuth1968    Donald E. Knuth    TAOCP Vol 1    1968    Addison-Wesley    cs

    Go To    ${BASE_URL}/
    Input Text    name=author    nonexistent_author
    Input Text    name=year    1999
    Click Button    Hae

    Page Should Contain    Hakuehdoilla ei löytynyt viitteitä.
    Page Should Not Contain    TAOCP Vol 1

Non-Numeric Year Query Parameter Still Filters By Author
    Ensure Tag Exists    cs
    Ensure Tag Exists    latex
    Create Sample Book Citation    knuth1968    Donald E. Knuth    TAOCP Vol 1    1968    Addison-Wesley    cs
    Create Sample Book Citation    lamport1994    Leslie Lamport    LaTeX Guide    1994    Addison-Wesley    latex

    Go To    ${BASE_URL}/?author=Lamport&year=not-a-year

    Page Should Contain    LaTeX Guide
    Page Should Not Contain    TAOCP Vol 1

*** Keywords ***
Open Test Browser
    Open Browser    ${BASE_URL}/    ${BROWSER}
    Set Selenium Implicit Wait    5s

Reset Application Database
    ${response}=    GET    ${BASE_URL}/reset_db
    Should Be Equal As Integers    ${response.status_code}    200

Ensure Tag Exists
    [Arguments]    ${tag}
    Go To    ${BASE_URL}/add_reference?reference_type_name=book
    Wait Until Element Is Visible    name=tag_name    timeout=5s
    ${has_option}=    Run Keyword And Return Status
    ...    Page Should Contain Element    xpath=//select[@name='tag_name']/option[@value='${tag}']
    IF    not ${has_option}
        ${tag_input}=    Set Variable    xpath=//form[@action='/add_tag']//input[@name='tag_name']
        Wait Until Element Is Visible    ${tag_input}    timeout=5s
        Input Text    ${tag_input}    ${tag}
        Click Button    Lisää tagi
        Go To    ${BASE_URL}/add_reference?reference_type_name=book
        Wait Until Element Is Visible    name=tag_name    timeout=5s
    END

Create Sample Book Citation
    [Arguments]    ${key}    ${author}    ${title}    ${year}    ${publisher}    ${tag}
    Go To    ${BASE_URL}/add_reference?reference_type_name=book
    Wait Until Element Is Visible    name=citation_key    timeout=5s
    Input Text    name=citation_key    ${key}
    Select From List By Value    name=tag_name    ${tag}
    Input Text    name=author          ${author}
    Input Text    name=title           ${title}
    Input Text    name=year            ${year}
    Input Text    name=publisher       ${publisher}
    Click Button    Tallenna kirja
    Wait Until Location Is    ${BASE_URL}/    timeout=5s