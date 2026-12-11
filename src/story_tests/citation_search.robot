*** Settings ***
Resource          resource.robot
Suite Setup       Run Keywords    Set Suite Variable    ${HEADLESS}    true    AND    Set Suite Variable    ${DELAY}    0ms    AND    Open And Configure Browser
Suite Teardown    Close Browser
Test Setup        Reset Application

*** Test Cases ***
Search Citations By Partial Author Case-Insensitively
    Add Tag    cs
    Add Tag    latex
    Create Sample Book Citation    knuth1968    Donald E. Knuth    TAOCP Vol 1    1968    Addison-Wesley    cs
    Create Sample Book Citation    lamport1994    Leslie Lamport    LaTeX Guide    1994    Addison-Wesley    latex

    Go To    ${HOME_URL}/
    Fill Text    input[name="q"]    knuth
    Click    button >> text=Hae

    Get Text    body    *=    TAOCP Vol 1
    ${body}=    Get Text    body
    Should Not Contain    ${body}    LaTeX Guide

Search Citations By Exact Year
    Add Tag    cs
    Add Tag    alg
    Add Tag    latex
    Create Sample Book Citation    knuth1968    Donald E. Knuth    TAOCP Vol 1    1968    Addison-Wesley    cs
    Create Sample Book Citation    dijkstra1968    Edsger Dijkstra    Go To Harmful    1968    ACM    alg
    Create Sample Book Citation    lamport1994    Leslie Lamport    LaTeX Guide    1994    Addison-Wesley    latex

    Go To    ${HOME_URL}/
    Fill Text    input[name="year_from"]    1968
    Fill Text    input[name="year_to"]    1968
    Click    button >> text=Hae

    Get Text    body    *=    TAOCP Vol 1
    Get Text    body    *=    Go To Harmful
    ${body}=    Get Text    body
    Should Not Contain    ${body}    LaTeX Guide

Search Citations By Year Range
    Add Tag    cs
    Add Tag    alg
    Create Sample Book Citation    knuth2008    Donald E. Knuth    Modern Computing    2008    Addison-Wesley    cs
    Create Sample Book Citation    lamport2018    Leslie Lamport    Modern Typesetting    2018    Addison-Wesley    alg
    Create Sample Book Citation    knuth1997    Donald E. Knuth    Classic Computing    1997    Addison-Wesley    cs

    Go To    ${HOME_URL}/
    Fill Text    input[name="year_from"]    2000
    Fill Text    input[name="year_to"]    2010
    Click    button >> text=Hae

    Get Text    body    *=    Modern Computing
    ${body}=    Get Text    body
    Should Not Contain    ${body}    Modern Typesetting
    Should Not Contain    ${body}    Classic Computing

Search Citations By Combined Author And Year
    Add Tag    cs
    Add Tag    latex
    Create Sample Book Citation    knuth1968    Donald E. Knuth    First Knuth    1968    Addison-Wesley    cs
    Create Sample Book Citation    knuth1973    Donald E. Knuth    Sorting Search    1973    Addison-Wesley    cs
    Create Sample Book Citation    lamport1973    Leslie Lamport    Early Lamport    1973    Addison-Wesley    latex

    Go To    ${HOME_URL}/
    Fill Text    input[name="q"]    Knuth
    Fill Text    input[name="year_from"]    1973
    Fill Text    input[name="year_to"]    1973
    Click    button >> text=Hae

    Get Text    body    *=    Sorting Search
    ${body}=    Get Text    body
    Should Not Contain    ${body}    First Knuth
    Should Not Contain    ${body}    Early Lamport

Empty Search Returns All Citations
    Add Tag    cs
    Add Tag    latex
    Create Sample Book Citation    knuth1968    Donald E. Knuth    TAOCP Vol 1    1968    Addison-Wesley    cs
    Create Sample Book Citation    lamport1994    Leslie Lamport    LaTeX Guide    1994    Addison-Wesley    latex

    Go To    ${HOME_URL}/
    Click    button >> text=Hae

    Get Text    body    *=    TAOCP Vol 1
    Get Text    body    *=    LaTeX Guide

Search With No Matching Results
    Add Tag    cs
    Create Sample Book Citation    knuth1968    Donald E. Knuth    TAOCP Vol 1    1968    Addison-Wesley    cs

    Go To    ${HOME_URL}/
    Fill Text    input[name="q"]    nonexistent_author
    Fill Text    input[name="year_from"]    1999
    Fill Text    input[name="year_to"]    1999
    Click    button >> text=Hae

    Get Text    body    *=    Hakuehdoilla ei löytynyt viitteitä.
    ${body}=    Get Text    body
    Should Not Contain    ${body}    TAOCP Vol 1

Non-Numeric Year Query Parameter Still Filters By Search
    Add Tag    cs
    Add Tag    latex
    Create Sample Book Citation    knuth1968    Donald E. Knuth    TAOCP Vol 1    1968    Addison-Wesley    cs
    Create Sample Book Citation    lamport1994    Leslie Lamport    LaTeX Guide    1994    Addison-Wesley    latex

    Go To    ${HOME_URL}/?q=Lamport&year_from=not-a-year

    Get Text    body    *=    LaTeX Guide
    ${body}=    Get Text    body
    Should Not Contain    ${body}    TAOCP Vol 1

Reference List Is Newest First By Default
    Add Tag    cs
    Create Sample Book Citation    first2000    Author One    First Book    2000    Publisher    cs
    Create Sample Book Citation    second2001    Author Two    Second Book    2001    Publisher    cs
    Go To    ${HOME_URL}/
    Get Text    tbody tr:first-child    *=    second2001

Reference List Can Be Sorted Oldest First
    Add Tag    cs
    Create Sample Book Citation    first2000    Author One    First Book    2000    Publisher    cs
    Create Sample Book Citation    second2001    Author Two    Second Book    2001    Publisher    cs
    Go To    ${HOME_URL}/
    Click    button[name="flip"]
    Get Text    tbody tr:first-child    *=    first2000

Reference List Can Be Sorted By Author
    Add Tag    cs
    Create Sample Book Citation    bertta2000    Bertta Beta    First Book    2000    Publisher    cs
    Create Sample Book Citation    aaro2001    Aaro Alfa    Second Book    2001    Publisher    cs
    Go To    ${HOME_URL}/
    Select Options By    id=sort    value    author
    Get Text    tbody tr:first-child    *=    aaro2001
    Click    button[name="flip"]
    Get Text    tbody tr:first-child    *=    bertta2000

Reference List Can Be Sorted By Title
    Add Tag    cs
    Create Sample Book Citation    zeta2000    Author One    Zeta Book    2000    Publisher    cs
    Create Sample Book Citation    alpha2001    Author Two    Alpha Book    2001    Publisher    cs
    Go To    ${HOME_URL}/
    Select Options By    id=sort    value    title
    Get Text    tbody tr:first-child    *=    alpha2001

Columns Can Be Hidden
    Create Sample Book Citation    Knuth84    Donald Knuth    The TeXbook    1984    Addison    Gradu
    Go To    ${HOME_URL}/
    Get Element Count    th >> text="Otsikko"    ==    1
    Uncheck Checkbox    input[name="cols"][value="title"]
    Get Url    *=    columns_set=1
    Get Element Count    th >> text="Otsikko"    ==    0
    Get Element Count    th >> text="Avain"    ==    1

Comment Column Can Be Shown
    Create Sample Book Citation    Knuth84    Donald Knuth    The TeXbook    1984    Addison    Gradu
    Go To    ${HOME_URL}/
    Get Element Count    th >> text="Kommentti"    ==    0
    Check Checkbox    input[name="cols"][value="comment"]
    Get Url    *=    columns_set=1
    Get Element Count    th >> text="Kommentti"    ==    1

Column Selection Is Remembered
    Create Sample Book Citation    Knuth84    Donald Knuth    The TeXbook    1984    Addison    Gradu
    Go To    ${HOME_URL}/
    Uncheck Checkbox    input[name="cols"][value="title"]
    Get Url    *=    columns_set=1
    Get Element Count    th >> text="Otsikko"    ==    0
    Go To    ${HOME_URL}/add_reference
    Go To    ${HOME_URL}/
    Get Element Count    th >> text="Otsikko"    ==    0

Search Uses Only Visible Columns
    Create Sample Book Citation    Knuth84    Donald Knuth    The TeXbook    1984    Addison    Gradu
    Go To    ${HOME_URL}/
    Fill Text    input[name="q"]    texbook
    Click    button >> text=Hae
    Get Text    tbody    *=    Knuth84
    Uncheck Checkbox    input[name="cols"][value="title"]
    Get Url    not contains    cols=title
    Get Text    .empty    ==    Hakuehdoilla ei löytynyt viitteitä.

*** Keywords ***
Create Sample Book Citation
    [Arguments]    ${key}    ${author}    ${title}    ${year}    ${publisher}    ${tag}
    Go To    ${HOME_URL}/add_reference?tag_name=${tag}&reference_type_name=book
    Fill Text    input[name="citation_key"]    ${key}
    Select Options By    select[name="tag_name"]    value    ${tag}
    Fill Text    input[name="author"]    ${author}
    Fill Text    input[name="title"]    ${title}
    Fill Text    input[name="year"]    ${year}
    Fill Text    input[name="publisher"]    ${publisher}
    Click    button >> text=Tallenna kirja
    Get Url    ==    ${HOME_URL}/
