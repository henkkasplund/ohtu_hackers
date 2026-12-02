*** Settings ***
Resource         resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Application

*** Test Cases ***
Reference List Shows Key Columns
    Add Book  Martin09  Clean Code
    Get Text  thead  *=  Avain
    Get Text  thead  *=  Kirjoittaja
    Get Text  thead  *=  Otsikko
    Get Text  thead  *=  Vuosi
    Get Text  thead  *=  Julkaisu
    Get Text  thead  *=  Tyyppi
    Get Text  thead  *=  Tagi

Publication Column Shows Publisher Of Book
    Add Book  Martin09  Clean Code
    Get Text  tbody tr  *=  Prentice Hall

Tag Is Shown In Reference List
    Add Book  Martin09  Clean Code
    Get Text  tbody tr  *=  Gradu

Comment Is Saved And Can Be Edited
    Add Book  Martin09  Clean Code  Initial comment
    Click  text=Martin09
    Get Text  tbody tr  *=  Initial comment

    Click  button >> text=Muokkaa
    Get Text  id=comment  ==  Initial comment
    Fill Text  id=comment  Updated comment
    Click  button >> text=Muokkaa kirja
    Get Text  tbody tr  *=  Updated comment

Long Title Is Truncated And Full Title Is Shown On Hover
    Add Book  Martin09  Clean Code: A Handbook of Agile Software Craftsmanship
    Get Text  tbody tr  *=  ...
    Get Attribute  td[title^="Clean Code: A Handbook"]  title  ==  Clean Code: A Handbook of Agile Software Craftsmanship

Reference Page Shows All Fields
    Add Book  Martin09  Clean Code: A Handbook of Agile Software Craftsmanship
    Click  text=Martin09
    Get Text  body  *=  Clean Code: A Handbook of Agile Software Craftsmanship
    Get Text  body  *=  Prentice Hall
    Get Text  body  *=  Gradu

*** Keywords ***
Add Book
    [Arguments]  ${key}  ${title}  ${comment}=${EMPTY}
    Go To  ${HOME_URL}/add_reference
    Select Options By  id=reference_type_name  label  Kirja
    Click  button >> text=Valitse
    Fill Text  id=citation_key  ${key}
    Select Options By  select#tag_name  label  Gradu
    Fill Text  id=author  Robert Martin
    Fill Text  id=title  ${title}
    Fill Text  id=year  2008
    Fill Text  id=publisher  Prentice Hall
    Fill Text  id=comment  ${comment}
    Click  button >> text=Tallenna kirja
    Go To  ${HOME_URL}
