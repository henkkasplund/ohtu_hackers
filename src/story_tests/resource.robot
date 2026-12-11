*** Settings ***
Library  Browser

*** Variables ***
${SERVER}     localhost:5001
${DELAY}      500ms
${HOME_URL}   http://${SERVER}
${RESET_URL}  http://${SERVER}/reset_db
${BROWSER}    chromium
${HEADLESS}   false

*** Keywords ***
Open And Configure Browser
    IF  $HEADLESS == 'true'
        New Browser  browser=${BROWSER}  headless=True
    ELSE
        New Browser  browser=${BROWSER}  headless=False  slowMo=${DELAY}
    END
    New Context
    New Page  about:blank

Reset Application
    Go To  ${RESET_URL}
    Get Text  body  *=  db reset
    Add Tag    Gradu
    Delete All Cookies

Add Tag
    [Arguments]    ${tag_name}
    Go To    ${HOME_URL}/tags
    Fill Text    input#new_tag_name    ${tag_name}
    Click  form[action="/add_tag"] button[type="submit"]

Choose Reference Tag
    [Arguments]    ${tag_name}
    Select Options By    id=tag_name    label    ${tag_name}
    Click    button >> text=Jatka
