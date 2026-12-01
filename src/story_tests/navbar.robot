*** Settings ***
Resource         resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Application

*** Test Cases ***
Navbar Links Open Correct Pages
    Go To  ${HOME_URL}
    Click  nav >> text=Lisää viite
    Get Url  ==  ${HOME_URL}/add_reference
    Click  nav >> text=BibTeX
    Get Url  ==  ${HOME_URL}/download
    Click  nav >> text=Viiteluettelo
    Get Title  ==  Viiteluettelo

Navbar Is Shown On All Pages
    Go To  ${HOME_URL}
    Get Element Count  nav >> text=Lisää viite  ==  1
    Go To  ${HOME_URL}/add_reference
    Get Element Count  nav >> text=Lisää viite  ==  1
    Go To  ${HOME_URL}/download
    Get Element Count  nav >> text=Lisää viite  ==  1

Current Page Is Highlighted In Navbar
    Go To  ${HOME_URL}/add_reference
    Get Attribute  nav >> text=Lisää viite  class  ==  active
    Go To  ${HOME_URL}
    Get Attribute  nav >> text=Viiteluettelo  class  ==  active
