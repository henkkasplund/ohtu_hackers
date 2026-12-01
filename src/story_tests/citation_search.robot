*** Settings ***
Library           RequestsLibrary
Library           Collections
Suite Setup       Create Session    app    ${BASE_URL}
Suite Teardown    Delete All Sessions
Test Setup        Reset Application Database

*** Variables ***
${BASE_URL}       http://127.0.0.1:5001

*** Test Cases ***
Search Citations By Partial Author Case-Insensitively
    Ensure Tag Exists    cs
    Ensure Tag Exists    latex
    Create Sample Book Citation    knuth1968    Donald E. Knuth    TAOCP Vol 1    1968    Addison-Wesley    cs
    Create Sample Book Citation    lamport1994    Leslie Lamport    LaTeX Guide    1994    Addison-Wesley    latex

    &{params}=    Create Dictionary    author=knuth
    ${response}=    GET On Session    app    /    params=${params}
    Status Should Be    200    ${response}
    Should Contain    ${response.text}    TAOCP Vol 1
    Should Not Contain    ${response.text}    LaTeX Guide

Search Citations By Exact Year
    Ensure Tag Exists    cs
    Ensure Tag Exists    alg
    Ensure Tag Exists    latex
    Create Sample Book Citation    knuth1968    Donald E. Knuth    TAOCP Vol 1    1968    Addison-Wesley    cs
    Create Sample Book Citation    dijkstra1968    Edsger Dijkstra    Go To Harmful    1968    ACM    alg
    Create Sample Book Citation    lamport1994    Leslie Lamport    LaTeX Guide    1994    Addison-Wesley    latex

    &{params}=    Create Dictionary    year=1968
    ${response}=    GET On Session    app    /    params=${params}
    Status Should Be    200    ${response}
    Should Contain    ${response.text}    TAOCP Vol 1
    Should Contain    ${response.text}    Go To Harmful
    Should Not Contain    ${response.text}    LaTeX Guide

Search Citations By Combined Author And Year
    Ensure Tag Exists    cs
    Ensure Tag Exists    latex
    Create Sample Book Citation    knuth1968    Donald E. Knuth    First Knuth    1968    Addison-Wesley    cs
    Create Sample Book Citation    knuth1973    Donald E. Knuth    Sorting Search    1973    Addison-Wesley    cs
    Create Sample Book Citation    lamport1973    Leslie Lamport    Early Lamport    1973    Addison-Wesley    latex

    &{params}=    Create Dictionary    author=Knuth    year=1973
    ${response}=    GET On Session    app    /    params=${params}
    Status Should Be    200    ${response}
    Should Contain    ${response.text}    Sorting Search
    Should Not Contain    ${response.text}    First Knuth
    Should Not Contain    ${response.text}    Early Lamport

Empty Search Returns All Citations
    Ensure Tag Exists    cs
    Ensure Tag Exists    latex
    Create Sample Book Citation    knuth1968    Donald E. Knuth    TAOCP Vol 1    1968    Addison-Wesley    cs
    Create Sample Book Citation    lamport1994    Leslie Lamport    LaTeX Guide    1994    Addison-Wesley    latex

    ${response}=    GET On Session    app    /
    Status Should Be    200    ${response}
    Should Contain    ${response.text}    TAOCP Vol 1
    Should Contain    ${response.text}    LaTeX Guide

Search With No Matching Results
    Ensure Tag Exists    cs
    Create Sample Book Citation    knuth1968    Donald E. Knuth    TAOCP Vol 1    1968    Addison-Wesley    cs

    &{params}=    Create Dictionary    author=nonexistent_author    year=1999
    ${response}=    GET On Session    app    /    params=${params}
    Status Should Be    200    ${response}
    Should Contain    ${response.text}    Hakuehdoilla ei löytynyt viitteitä.
    Should Not Contain    ${response.text}    TAOCP Vol 1

Non-Numeric Year Query Parameter Still Filters By Author
    Ensure Tag Exists    cs
    Ensure Tag Exists    latex
    Create Sample Book Citation    knuth1968    Donald E. Knuth    TAOCP Vol 1    1968    Addison-Wesley    cs
    Create Sample Book Citation    lamport1994    Leslie Lamport    LaTeX Guide    1994    Addison-Wesley    latex

    &{params}=    Create Dictionary    author=Lamport    year=not-a-year
    ${response}=    GET On Session    app    /    params=${params}
    Status Should Be    200    ${response}
    Should Contain    ${response.text}    LaTeX Guide
    Should Not Contain    ${response.text}    TAOCP Vol 1

*** Keywords ***
Reset Application Database
    ${response}=    GET On Session    app    /reset_db
    Status Should Be    200    ${response}

Ensure Tag Exists
    [Arguments]    ${tag}
    ${page}=    GET On Session    app    /add_reference    params=reference_type_name=book
    ${already_present}=    Run Keyword And Return Status
    ...    Should Contain    ${page.text}    value="${tag}"
    IF    not ${already_present}
        &{data}=    Create Dictionary    tag_name=${tag}
        ${resp}=    POST On Session    app    /add_tag    data=${data}    allow_redirects=${True}
        Status Should Be    200    ${resp}
    END

Create Sample Book Citation
    [Arguments]    ${key}    ${author}    ${title}    ${year}    ${publisher}    ${tag}
    &{data}=    Create Dictionary
    ...    reference_type_name=book
    ...    citation_key=${key}
    ...    tag_name=${tag}
    ...    author=${author}
    ...    title=${title}
    ...    year=${year}
    ...    publisher=${publisher}
    ${response}=    POST On Session    app    /add_reference    data=${data}    allow_redirects=${True}
    Status Should Be    200    ${response}