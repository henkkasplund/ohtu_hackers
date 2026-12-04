*** Settings ***
Resource         resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Application

*** Test Cases ***
Tag Management Is On Its Own Page
    [Tags]    tag-management
    Go To    ${HOME_URL}/tags
    Get Text    h1    ==    Tägien hallinta
    Get Element Count    form[action="/add_tag"]    ==    1
    Get Element Count    form[action="/delete_tag"]    ==    1

    Go To    ${HOME_URL}/add_reference
    Get Element Count    form[action="/add_tag"]    ==    0
    Get Element Count    input#new_tag_name    ==    0

Adding And Removing A Tag
    [Tags]    tag-management
    Add Tag    Temporary
    Go To    ${HOME_URL}/tags
    Get Text    body    *=    Temporary

    Select Options By    id=delete_tag_id    label    Temporary
    Click    form[action="/delete_tag"] button[type="submit"]
    Get Url    ==    ${HOME_URL}/tags
    ${page_text}=    Get Text    body
    Should Not Contain    ${page_text}    Temporary
    Should Contain    ${page_text}    Gradu
