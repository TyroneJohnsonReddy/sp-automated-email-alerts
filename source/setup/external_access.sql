// network rules and external access integration has been set up, below is for reference


USE ROLE ACCOUNTADMIN; 

USE SCHEMA IK_DEV.AUTOMATION ;

CREATE or replace SECRET ik_dev.automation.smtp_integration_credentials
TYPE = password
USERNAME ='[REDACTED]'
PASSWORD='[REDACTED]' ;


CREATE OR REPLACE NETWORK RULE ik_dev.automation.external_access_rule
TYPE = HOST_PORT
MODE = EGRESS
VALUE_LIST = ('smtp.office365.com:587');


CREATE OR REPLACE EXTERNAL ACCESS INTEGRATION SMPT_ACCESS_INTEGRATION
ALLOWED_NETWORK_RULES = (ik_dev.automation.external_access_rule)
ALLOWED_AUTHENTICATION_SECRETS = (ik_dev.automation.smtp_integration_credentials)
ENABLED = true;

grant usage on integration SMPT_ACCESS_INTEGRATION to role 
SYSADMIN ; 