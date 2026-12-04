*** Settings ***
Resource         resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Theme

*** Test Cases ***
Default Theme Is Dark
    Go To  ${HOME_URL}
    Get Attribute  html  data-theme  ==  dark
    Get Attribute  nav >> .theme-toggle  aria-checked  ==  true

User Can Switch To Light Theme
    Go To  ${HOME_URL}
    Click  nav >> .theme-toggle
    Get Attribute  html  data-theme  ==  light
    Get Attribute  nav >> .theme-toggle  aria-checked  ==  false

Theme Stays When Moving Between Pages
    Go To  ${HOME_URL}
    Click  nav >> .theme-toggle
    Click  nav >> text=Lisää viite
    Get Attribute  html  data-theme  ==  light

User Can Switch Back To Dark Theme
    Go To  ${HOME_URL}
    Click  nav >> .theme-toggle
    Click  nav >> .theme-toggle
    Get Attribute  html  data-theme  ==  dark

Switching Theme Keeps User On Same Page
    Go To  ${HOME_URL}/download
    Click  nav >> .theme-toggle
    Get Url  ==  ${HOME_URL}/download

*** Keywords ***
Reset Theme
    Reset Application
    Delete All Cookies
