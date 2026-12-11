# ZAP Scanning Report

ZAP by [Checkmarx](https://checkmarx.com/).


## Summary of Alerts

| Risk Level | Number of Alerts |
| --- | --- |
| High | 0 |
| Medium | 0 |
| Low | 1 |
| Informational | 3 |




## Insights

| Level | Reason | Site | Description | Statistic |
| --- | --- | --- | --- | --- |
| Medium | Exceeded High | https://nginx | Percentage of responses with status code 4xx | 88 % |
| Info | Informational | http://nginx | Percentage of responses with status code 3xx | 100 % |
| Info | Informational | https://nginx | Percentage of responses with status code 2xx | 11 % |
| Info | Informational | https://nginx | Percentage of endpoints with content type application/json | 100 % |
| Info | Informational | https://nginx | Percentage of endpoints with method DELETE | 1 % |
| Info | Informational | https://nginx | Percentage of endpoints with method GET | 61 % |
| Info | Informational | https://nginx | Percentage of endpoints with method POST | 34 % |
| Info | Informational | https://nginx | Percentage of endpoints with method PUT | 1 % |
| Info | Informational | https://nginx | Count of total endpoints | 307    |
| Info | Informational | https://nginx | Percentage of slow responses | 1 % |







## Alerts

| Name | Risk Level | Number of Instances |
| --- | --- | --- |
| Timestamp Disclosure - Unix | Low | Systemic |
| A Client Error response code was returned by the server | Informational | 306 |
| Re-examine Cache-control Directives | Informational | Systemic |
| User Agent Fuzzer | Informational | Systemic |




## Alert Detail



### [ Timestamp Disclosure - Unix ](https://www.zaproxy.org/docs/alerts/10096/)



##### Low (Low)

### Description

A timestamp was disclosed by the application/web server. - Unix

* URL: https://nginx/api/v1/admin/courses/2
  * Node Name: `https://nginx/api/v1/admin/courses/2`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `1796973296`
  * Other Info: `1796973296, which evaluates to: 2026-12-11 07:14:56.`
* URL: https://nginx/api/v1/courses/2
  * Node Name: `https://nginx/api/v1/courses/2`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `1796973296`
  * Other Info: `1796973296, which evaluates to: 2026-12-11 07:14:56.`
* URL: https://nginx/api/v1/admin/courses
  * Node Name: `https://nginx/api/v1/admin/courses ()({title,description,passing_score})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `1796973442`
  * Other Info: `1796973442, which evaluates to: 2026-12-11 07:17:22.`
* URL: https://nginx/api/v1/lessons/2/attempts
  * Node Name: `https://nginx/api/v1/lessons/2/attempts ()({answers:[{question_id,option}]})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `1796973443`
  * Other Info: `1796973443, which evaluates to: 2026-12-11 07:17:23.`
* URL: https://nginx/api/v1/lessons/2/complete
  * Node Name: `https://nginx/api/v1/lessons/2/complete`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `1796973296`
  * Other Info: `1796973296, which evaluates to: 2026-12-11 07:14:56.`

Instances: Systemic


### Solution

Manually confirm that the timestamp data is not sensitive, and that the data cannot be aggregated to disclose exploitable patterns.

### Reference


* [ https://cwe.mitre.org/data/definitions/200.html ](https://cwe.mitre.org/data/definitions/200.html)


#### CWE Id: [ 497 ](https://cwe.mitre.org/data/definitions/497.html)


#### WASC Id: 13

#### Source ID: 3

### [ A Client Error response code was returned by the server ](https://www.zaproxy.org/docs/alerts/100000/)



##### Informational (High)

### Description

A response code of 422 was returned by the server.
This may indicate that the application is failing to handle unexpected input correctly.
Raised by the 'Alert on HTTP Response Code Error' script

* URL: https://nginx/api/v1/admin/courses/2
  * Node Name: `https://nginx/api/v1/admin/courses/2`
  * Method: `DELETE`
  * Parameter: ``
  * Attack: ``
  * Evidence: `409`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/2/
  * Node Name: `https://nginx/api/v1/admin/courses/2/`
  * Method: `DELETE`
  * Parameter: ``
  * Attack: ``
  * Evidence: `409`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/2
  * Node Name: `https://nginx/api/v1/admin/lessons/2`
  * Method: `DELETE`
  * Parameter: ``
  * Attack: ``
  * Evidence: `409`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/2/
  * Node Name: `https://nginx/api/v1/admin/lessons/2/`
  * Method: `DELETE`
  * Parameter: ``
  * Attack: ``
  * Evidence: `409`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/questions/2
  * Node Name: `https://nginx/api/v1/admin/questions/2`
  * Method: `DELETE`
  * Parameter: ``
  * Attack: ``
  * Evidence: `409`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/questions/2/
  * Node Name: `https://nginx/api/v1/admin/questions/2/`
  * Method: `DELETE`
  * Parameter: ``
  * Attack: ``
  * Evidence: `409`
  * Other Info: ``
* URL: https://nginx
  * Node Name: `https://nginx`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx%3Faaa=bbb
  * Node Name: `https://nginx (aaa)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `400`
  * Other Info: ``
* URL: https://nginx%3Fclass.module.classLoader.DefaultAssertionStatus=nonsense
  * Node Name: `https://nginx (class.module.classLoader.DefaultAssertio...)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `400`
  * Other Info: ``
* URL: https://nginx/
  * Node Name: `https://nginx/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/.DS_Store
  * Node Name: `https://nginx/.DS_Store`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/._darcs
  * Node Name: `https://nginx/._darcs`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/.bzr
  * Node Name: `https://nginx/.bzr`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/.env
  * Node Name: `https://nginx/.env`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/.git/config
  * Node Name: `https://nginx/.git/config`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/.hg
  * Node Name: `https://nginx/.hg`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/.htaccess
  * Node Name: `https://nginx/.htaccess`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/.idea/WebServers.xml
  * Node Name: `https://nginx/.idea/WebServers.xml`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/.php_cs.cache
  * Node Name: `https://nginx/.php_cs.cache`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/.ssh/id_dsa
  * Node Name: `https://nginx/.ssh/id_dsa`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/.ssh/id_rsa
  * Node Name: `https://nginx/.ssh/id_rsa`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/.svn/entries
  * Node Name: `https://nginx/.svn/entries`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/.svn/wc.db
  * Node Name: `https://nginx/.svn/wc.db`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/.zap4936683090190095310
  * Node Name: `https://nginx/.zap4936683090190095310`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/1943546156545205604
  * Node Name: `https://nginx/1943546156545205604`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/BitKeeper
  * Node Name: `https://nginx/BitKeeper`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/CHANGELOG.txt
  * Node Name: `https://nginx/CHANGELOG.txt`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/CVS/root
  * Node Name: `https://nginx/CVS/root`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/DEADJOE
  * Node Name: `https://nginx/DEADJOE`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/FileZilla.xml
  * Node Name: `https://nginx/FileZilla.xml`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/WEB-INF/applicationContext.xml
  * Node Name: `https://nginx/WEB-INF/applicationContext.xml`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/WEB-INF/web.xml
  * Node Name: `https://nginx/WEB-INF/web.xml`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/WS_FTP.INI
  * Node Name: `https://nginx/WS_FTP.INI`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/WS_FTP.ini
  * Node Name: `https://nginx/WS_FTP.ini`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/WinSCP.ini
  * Node Name: `https://nginx/WinSCP.ini`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/_framework/blazor.boot.json
  * Node Name: `https://nginx/_framework/blazor.boot.json`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/_wpeprivate/config.json
  * Node Name: `https://nginx/_wpeprivate/config.json`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/adminer.php
  * Node Name: `https://nginx/adminer.php`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api
  * Node Name: `https://nginx/api`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api%3Fclass.module.classLoader.DefaultAssertionStatus=nonsense
  * Node Name: `https://nginx/api (class.module.classLoader.DefaultAssertio...)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api-docs
  * Node Name: `https://nginx/api-docs ()({title,content,position})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/
  * Node Name: `https://nginx/api/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/.env
  * Node Name: `https://nginx/api/.env`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/.htaccess
  * Node Name: `https://nginx/api/.htaccess`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/4321452559263048987
  * Node Name: `https://nginx/api/4321452559263048987`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/trace.axd
  * Node Name: `https://nginx/api/trace.axd`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1
  * Node Name: `https://nginx/api/v1`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1%3Fclass.module.classLoader.DefaultAssertionStatus=nonsense
  * Node Name: `https://nginx/api/v1 (class.module.classLoader.DefaultAssertio...)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/
  * Node Name: `https://nginx/api/v1/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/.env
  * Node Name: `https://nginx/api/v1/.env`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/.htaccess
  * Node Name: `https://nginx/api/v1/.htaccess`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/4501583962918818878
  * Node Name: `https://nginx/api/v1/4501583962918818878`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin
  * Node Name: `https://nginx/api/v1/admin`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin%3Fclass.module.classLoader.DefaultAssertionStatus=nonsense
  * Node Name: `https://nginx/api/v1/admin (class.module.classLoader.DefaultAssertio...)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/
  * Node Name: `https://nginx/api/v1/admin/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/.env
  * Node Name: `https://nginx/api/v1/admin/.env`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/.htaccess
  * Node Name: `https://nginx/api/v1/admin/.htaccess`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/3931129711523270936
  * Node Name: `https://nginx/api/v1/admin/3931129711523270936`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses%3Flimit=20&offset=0&published=&class.module.classLoader.DefaultAssertionStatus=nonsense
  * Node Name: `https://nginx/api/v1/admin/courses (class.module.classLoader.DefaultAssertio...,limit,offset,published)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses%3Flimit=20&offset=0&published=
  * Node Name: `https://nginx/api/v1/admin/courses (limit,offset,published)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/.env
  * Node Name: `https://nginx/api/v1/admin/courses/.env`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/.htaccess
  * Node Name: `https://nginx/api/v1/admin/courses/.htaccess`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/2/.env
  * Node Name: `https://nginx/api/v1/admin/courses/2/.env`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/2/.htaccess
  * Node Name: `https://nginx/api/v1/admin/courses/2/.htaccess`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/2/6697370335414543019
  * Node Name: `https://nginx/api/v1/admin/courses/2/6697370335414543019`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/2/actuator/health
  * Node Name: `https://nginx/api/v1/admin/courses/2/actuator/health`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/2/lessons%3Flimit=c%253A%252FWindows%252Fsystem.ini&offset=0
  * Node Name: `https://nginx/api/v1/admin/courses/2/lessons (limit,offset)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/2/trace.axd
  * Node Name: `https://nginx/api/v1/admin/courses/2/trace.axd`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/5256346205677636049
  * Node Name: `https://nginx/api/v1/admin/courses/5256346205677636049`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/trace.axd
  * Node Name: `https://nginx/api/v1/admin/courses/trace.axd`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons
  * Node Name: `https://nginx/api/v1/admin/lessons`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons%3Fclass.module.classLoader.DefaultAssertionStatus=nonsense
  * Node Name: `https://nginx/api/v1/admin/lessons (class.module.classLoader.DefaultAssertio...)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/
  * Node Name: `https://nginx/api/v1/admin/lessons/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/.env
  * Node Name: `https://nginx/api/v1/admin/lessons/.env`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/.htaccess
  * Node Name: `https://nginx/api/v1/admin/lessons/.htaccess`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/2/.env
  * Node Name: `https://nginx/api/v1/admin/lessons/2/.env`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/2/.htaccess
  * Node Name: `https://nginx/api/v1/admin/lessons/2/.htaccess`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/2/2768379970130494092
  * Node Name: `https://nginx/api/v1/admin/lessons/2/2768379970130494092`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/2/questions%3Flimit=c%253A%252FWindows%252Fsystem.ini&offset=0
  * Node Name: `https://nginx/api/v1/admin/lessons/2/questions (limit,offset)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/2/trace.axd
  * Node Name: `https://nginx/api/v1/admin/lessons/2/trace.axd`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/6974108123324388710
  * Node Name: `https://nginx/api/v1/admin/lessons/6974108123324388710`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/trace.axd
  * Node Name: `https://nginx/api/v1/admin/lessons/trace.axd`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/questions
  * Node Name: `https://nginx/api/v1/admin/questions`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/questions%3Fclass.module.classLoader.DefaultAssertionStatus=nonsense
  * Node Name: `https://nginx/api/v1/admin/questions (class.module.classLoader.DefaultAssertio...)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/questions/
  * Node Name: `https://nginx/api/v1/admin/questions/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/questions/.env
  * Node Name: `https://nginx/api/v1/admin/questions/.env`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/questions/.htaccess
  * Node Name: `https://nginx/api/v1/admin/questions/.htaccess`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/questions/2255564837029926584
  * Node Name: `https://nginx/api/v1/admin/questions/2255564837029926584`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/questions/trace.axd
  * Node Name: `https://nginx/api/v1/admin/questions/trace.axd`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/trace.axd
  * Node Name: `https://nginx/api/v1/admin/trace.axd`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/courses%3Flimit=c%253A%252FWindows%252Fsystem.ini&offset=0&search=ZAP
  * Node Name: `https://nginx/api/v1/courses (limit,offset,search)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/courses/.env
  * Node Name: `https://nginx/api/v1/courses/.env`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/courses/.htaccess
  * Node Name: `https://nginx/api/v1/courses/.htaccess`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/courses/2/.env
  * Node Name: `https://nginx/api/v1/courses/2/.env`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/courses/2/.htaccess
  * Node Name: `https://nginx/api/v1/courses/2/.htaccess`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/courses/2/482624006720456968
  * Node Name: `https://nginx/api/v1/courses/2/482624006720456968`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/courses/2/enroll
  * Node Name: `https://nginx/api/v1/courses/2/enroll`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/courses/2/enroll%3Fclass.module.classLoader.DefaultAssertionStatus=nonsense
  * Node Name: `https://nginx/api/v1/courses/2/enroll (class.module.classLoader.DefaultAssertio...)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/courses/2/trace.axd
  * Node Name: `https://nginx/api/v1/courses/2/trace.axd`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/courses/988266590407282993
  * Node Name: `https://nginx/api/v1/courses/988266590407282993`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/courses/trace.axd
  * Node Name: `https://nginx/api/v1/courses/trace.axd`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons
  * Node Name: `https://nginx/api/v1/lessons`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons%3Fclass.module.classLoader.DefaultAssertionStatus=nonsense
  * Node Name: `https://nginx/api/v1/lessons (class.module.classLoader.DefaultAssertio...)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons/
  * Node Name: `https://nginx/api/v1/lessons/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons/.env
  * Node Name: `https://nginx/api/v1/lessons/.env`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons/.htaccess
  * Node Name: `https://nginx/api/v1/lessons/.htaccess`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons/2/.env
  * Node Name: `https://nginx/api/v1/lessons/2/.env`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons/2/.htaccess
  * Node Name: `https://nginx/api/v1/lessons/2/.htaccess`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons/2/6702382889944465550
  * Node Name: `https://nginx/api/v1/lessons/2/6702382889944465550`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons/2/attempts
  * Node Name: `https://nginx/api/v1/lessons/2/attempts ()({answers:[{question_id,option}]})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons/2/attempts%3Fclass.module.classLoader.DefaultAssertionStatus=nonsense
  * Node Name: `https://nginx/api/v1/lessons/2/attempts (class.module.classLoader.DefaultAssertio...)({answers:[{question_id,option}]})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons/2/complete
  * Node Name: `https://nginx/api/v1/lessons/2/complete`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons/2/complete%3F-s
  * Node Name: `https://nginx/api/v1/lessons/2/complete (-s)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons/2/complete%3Fclass.module.classLoader.DefaultAssertionStatus=nonsense
  * Node Name: `https://nginx/api/v1/lessons/2/complete (class.module.classLoader.DefaultAssertio...)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons/2/trace.axd
  * Node Name: `https://nginx/api/v1/lessons/2/trace.axd`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons/7496153247801468029
  * Node Name: `https://nginx/api/v1/lessons/7496153247801468029`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons/trace.axd
  * Node Name: `https://nginx/api/v1/lessons/trace.axd`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/me/.env
  * Node Name: `https://nginx/api/v1/me/.env`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/me/.htaccess
  * Node Name: `https://nginx/api/v1/me/.htaccess`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/me/1104730693111404843
  * Node Name: `https://nginx/api/v1/me/1104730693111404843`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/me/attempts%3Flimit=20&offset=0&course_id=&lesson_id=&class.module.classLoader.DefaultAssertionStatus=nonsense
  * Node Name: `https://nginx/api/v1/me/attempts (class.module.classLoader.DefaultAssertio...,course_id,lesson_id,limit,offset)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/me/attempts%3Flimit=20&offset=0&course_id=&lesson_id=
  * Node Name: `https://nginx/api/v1/me/attempts (course_id,lesson_id,limit,offset)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/me/courses%3Flimit=c%253A%252FWindows%252Fsystem.ini&offset=0
  * Node Name: `https://nginx/api/v1/me/courses (limit,offset)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/me/courses/.env
  * Node Name: `https://nginx/api/v1/me/courses/.env`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/me/courses/.htaccess
  * Node Name: `https://nginx/api/v1/me/courses/.htaccess`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/me/courses/2
  * Node Name: `https://nginx/api/v1/me/courses/2`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/me/courses/2%3Fclass.module.classLoader.DefaultAssertionStatus=nonsense
  * Node Name: `https://nginx/api/v1/me/courses/2 (class.module.classLoader.DefaultAssertio...)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/me/courses/2/
  * Node Name: `https://nginx/api/v1/me/courses/2/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/me/courses/2/.env
  * Node Name: `https://nginx/api/v1/me/courses/2/.env`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/me/courses/2/.htaccess
  * Node Name: `https://nginx/api/v1/me/courses/2/.htaccess`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/me/courses/2/2112886565804918801
  * Node Name: `https://nginx/api/v1/me/courses/2/2112886565804918801`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/me/courses/2/trace.axd
  * Node Name: `https://nginx/api/v1/me/courses/2/trace.axd`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/me/courses/9154374952749489606
  * Node Name: `https://nginx/api/v1/me/courses/9154374952749489606`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/me/courses/trace.axd
  * Node Name: `https://nginx/api/v1/me/courses/trace.axd`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes%3Flimit=c%253A%252FWindows%252Fsystem.ini&offset=0
  * Node Name: `https://nginx/api/v1/me/practice-quizzes (limit,offset)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes/.env
  * Node Name: `https://nginx/api/v1/me/practice-quizzes/.env`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes/.htaccess
  * Node Name: `https://nginx/api/v1/me/practice-quizzes/.htaccess`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes/1208692372836950647
  * Node Name: `https://nginx/api/v1/me/practice-quizzes/1208692372836950647`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes/2/.env
  * Node Name: `https://nginx/api/v1/me/practice-quizzes/2/.env`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes/2/.htaccess
  * Node Name: `https://nginx/api/v1/me/practice-quizzes/2/.htaccess`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes/2/2432070581775713740
  * Node Name: `https://nginx/api/v1/me/practice-quizzes/2/2432070581775713740`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes/2/submit
  * Node Name: `https://nginx/api/v1/me/practice-quizzes/2/submit ()({answers:[{question_id,option}]})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes/2/submit%3Fclass.module.classLoader.DefaultAssertionStatus=nonsense
  * Node Name: `https://nginx/api/v1/me/practice-quizzes/2/submit (class.module.classLoader.DefaultAssertio...)({answers:[{question_id,option}]})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes/2/trace.axd
  * Node Name: `https://nginx/api/v1/me/practice-quizzes/2/trace.axd`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes/trace.axd
  * Node Name: `https://nginx/api/v1/me/practice-quizzes/trace.axd`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/me/trace.axd
  * Node Name: `https://nginx/api/v1/me/trace.axd`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/trace.axd
  * Node Name: `https://nginx/api/v1/trace.axd`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/app/etc/local.xml
  * Node Name: `https://nginx/app/etc/local.xml`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/composer.json
  * Node Name: `https://nginx/composer.json`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/composer.lock
  * Node Name: `https://nginx/composer.lock`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/config/database.yml
  * Node Name: `https://nginx/config/database.yml`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/config/databases.yml
  * Node Name: `https://nginx/config/databases.yml`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/core
  * Node Name: `https://nginx/core`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/docs/
  * Node Name: `https://nginx/docs/ ()({title,content,position})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/elmah.axd
  * Node Name: `https://nginx/elmah.axd`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/filezilla.xml
  * Node Name: `https://nginx/filezilla.xml`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/i.php
  * Node Name: `https://nginx/i.php`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/id_dsa
  * Node Name: `https://nginx/id_dsa`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/id_rsa
  * Node Name: `https://nginx/id_rsa`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/info.php
  * Node Name: `https://nginx/info.php`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/key.pem
  * Node Name: `https://nginx/key.pem`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/lfm.php
  * Node Name: `https://nginx/lfm.php`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/myserver.key
  * Node Name: `https://nginx/myserver.key`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/openapi.json
  * Node Name: `https://nginx/openapi.json ()({title,content,position})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/openapi.yaml
  * Node Name: `https://nginx/openapi.yaml ()({title,content,position})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/phpinfo.php
  * Node Name: `https://nginx/phpinfo.php`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/privatekey.key
  * Node Name: `https://nginx/privatekey.key`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/server-info
  * Node Name: `https://nginx/server-info`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/server-status
  * Node Name: `https://nginx/server-status`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/server.key
  * Node Name: `https://nginx/server.key`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/sftp-config.json
  * Node Name: `https://nginx/sftp-config.json`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/sitemanager.xml
  * Node Name: `https://nginx/sitemanager.xml`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/sites/default/files/.ht.sqlite
  * Node Name: `https://nginx/sites/default/files/.ht.sqlite`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/sites/default/private/files/backup_migrate/scheduled/test.txt
  * Node Name: `https://nginx/sites/default/private/files/backup_migrate/scheduled/test.txt`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/swagger
  * Node Name: `https://nginx/swagger ()({title,content,position})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/swagger-ui/
  * Node Name: `https://nginx/swagger-ui/ ()({title,content,position})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/swagger-ui/index.html
  * Node Name: `https://nginx/swagger-ui/index.html ()({title,content,position})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/swagger.json
  * Node Name: `https://nginx/swagger.json ()({title,content,position})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/swagger.yaml
  * Node Name: `https://nginx/swagger.yaml ()({title,content,position})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/swagger/ui/index.html
  * Node Name: `https://nginx/swagger/ui/index.html ()({title,content,position})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/test.php
  * Node Name: `https://nginx/test.php`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/trace.axd
  * Node Name: `https://nginx/trace.axd`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/v2/api-docs
  * Node Name: `https://nginx/v2/api-docs ()({title,content,position})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/v3/api-docs
  * Node Name: `https://nginx/v3/api-docs ()({title,content,position})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/vb_test.php
  * Node Name: `https://nginx/vb_test.php`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/vim_settings.xml
  * Node Name: `https://nginx/vim_settings.xml`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/winscp.ini
  * Node Name: `https://nginx/winscp.ini`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/ws_ftp.ini
  * Node Name: `https://nginx/ws_ftp.ini`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/zap8687330770463685083
  * Node Name: `https://nginx/zap8687330770463685083`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx
  * Node Name: `https://nginx ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/ (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/ (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api
  * Node Name: `https://nginx/api ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1
  * Node Name: `https://nginx/api/v1 ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1 (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1 (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin
  * Node Name: `https://nginx/api/v1/admin ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/admin (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/admin (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses
  * Node Name: `https://nginx/api/v1/admin/courses ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses
  * Node Name: `https://nginx/api/v1/admin/courses ()({title,description,passing_score})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/admin/courses (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/admin/courses (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses%3Flimit=20&offset=0&published=
  * Node Name: `https://nginx/api/v1/admin/courses (limit,offset,published)(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/2
  * Node Name: `https://nginx/api/v1/admin/courses/2 ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/2%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/admin/courses/2 (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/2%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/admin/courses/2 (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/2/lessons
  * Node Name: `https://nginx/api/v1/admin/courses/2/lessons ()(------2ed29cbf-a678-44bf-928d-93ecc57befb5
Content-Disposition: form-data; name="1"

{}
------2ed29cbf-a678-44bf-928d-93ecc57befb5
Content-Disposition: form-data; name="0"

["$1:a:a"]
------2ed29cbf-a678-44bf-928d-93ecc57befb5--
)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/2/lessons
  * Node Name: `https://nginx/api/v1/admin/courses/2/lessons ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/2/lessons
  * Node Name: `https://nginx/api/v1/admin/courses/2/lessons ()({title,content,position})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `409`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/2/lessons
  * Node Name: `https://nginx/api/v1/admin/courses/2/lessons ()({title,content,position})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/2/lessons%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/admin/courses/2/lessons (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/2/lessons%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/admin/courses/2/lessons (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/2/lessons%3Flimit=20&offset=0
  * Node Name: `https://nginx/api/v1/admin/courses/2/lessons (limit,offset)(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/2/lessons/
  * Node Name: `https://nginx/api/v1/admin/courses/2/lessons/ ()({title,content,position})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `409`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons
  * Node Name: `https://nginx/api/v1/admin/lessons ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/admin/lessons (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/admin/lessons (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/2
  * Node Name: `https://nginx/api/v1/admin/lessons/2 ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/2%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/admin/lessons/2 (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/2%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/admin/lessons/2 (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/2/questions
  * Node Name: `https://nginx/api/v1/admin/lessons/2/questions ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/2/questions
  * Node Name: `https://nginx/api/v1/admin/lessons/2/questions ()({prompt,options:[],correct_option,position})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `409`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/2/questions
  * Node Name: `https://nginx/api/v1/admin/lessons/2/questions ()({prompt,options:[],correct_option,position})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/2/questions%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/admin/lessons/2/questions (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/2/questions%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/admin/lessons/2/questions (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/2/questions%3Flimit=20&offset=0
  * Node Name: `https://nginx/api/v1/admin/lessons/2/questions (limit,offset)(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/2/questions/
  * Node Name: `https://nginx/api/v1/admin/lessons/2/questions/ ()({prompt,options:[],correct_option,position})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `409`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/questions
  * Node Name: `https://nginx/api/v1/admin/questions ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/questions%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/admin/questions (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/questions%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/admin/questions (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/questions/2
  * Node Name: `https://nginx/api/v1/admin/questions/2 ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/questions/2%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/admin/questions/2 (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/questions/2%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/admin/questions/2 (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/courses
  * Node Name: `https://nginx/api/v1/courses ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/courses%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/courses (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/courses%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/courses (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/courses%3Flimit=20&offset=0&search=ZAP
  * Node Name: `https://nginx/api/v1/courses (limit,offset,search)(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/courses/2
  * Node Name: `https://nginx/api/v1/courses/2 ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/courses/2%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/courses/2 (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/courses/2%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/courses/2 (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/courses/2/enroll
  * Node Name: `https://nginx/api/v1/courses/2/enroll`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `409`
  * Other Info: ``
* URL: https://nginx/api/v1/courses/2/enroll
  * Node Name: `https://nginx/api/v1/courses/2/enroll ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `409`
  * Other Info: ``
* URL: https://nginx/api/v1/courses/2/enroll%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/courses/2/enroll (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `409`
  * Other Info: ``
* URL: https://nginx/api/v1/courses/2/enroll%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/courses/2/enroll (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `409`
  * Other Info: ``
* URL: https://nginx/api/v1/courses/2/enroll/
  * Node Name: `https://nginx/api/v1/courses/2/enroll/`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `409`
  * Other Info: ``
* URL: https://nginx/api/v1/courses/2/lessons
  * Node Name: `https://nginx/api/v1/courses/2/lessons ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/courses/2/lessons%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/courses/2/lessons (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/courses/2/lessons%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/courses/2/lessons (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons
  * Node Name: `https://nginx/api/v1/lessons ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/lessons (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/lessons (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons/2
  * Node Name: `https://nginx/api/v1/lessons/2 ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons/2%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/lessons/2 (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons/2%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/lessons/2 (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons/2/attempts
  * Node Name: `https://nginx/api/v1/lessons/2/attempts ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons/2/attempts
  * Node Name: `https://nginx/api/v1/lessons/2/attempts ()({answers:[{question_id,option}]})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons/2/attempts%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/lessons/2/attempts (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/lessons/2/attempts%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/lessons/2/attempts (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/me
  * Node Name: `https://nginx/api/v1/me ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/me%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/me (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/me%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/me (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/me/attempts%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/me/attempts (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/me/attempts%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/me/attempts (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/me/attempts%3Flimit=20&offset=0&course_id=&lesson_id=
  * Node Name: `https://nginx/api/v1/me/attempts (course_id,lesson_id,limit,offset)(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/me/courses
  * Node Name: `https://nginx/api/v1/me/courses ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/me/courses%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/me/courses (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/me/courses%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/me/courses (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/me/courses%3Flimit=20&offset=0
  * Node Name: `https://nginx/api/v1/me/courses (limit,offset)(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/me/courses/2
  * Node Name: `https://nginx/api/v1/me/courses/2 ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/me/courses/2%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/me/courses/2 (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/me/courses/2%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/me/courses/2 (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/me/courses/2/progress
  * Node Name: `https://nginx/api/v1/me/courses/2/progress ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/me/courses/2/progress%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/me/courses/2/progress (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/me/courses/2/progress%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/me/courses/2/progress (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes
  * Node Name: `https://nginx/api/v1/me/practice-quizzes ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes
  * Node Name: `https://nginx/api/v1/me/practice-quizzes ()({course_id,question_count})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/me/practice-quizzes (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/me/practice-quizzes (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes%3Flimit=20&offset=0
  * Node Name: `https://nginx/api/v1/me/practice-quizzes (limit,offset)(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes/2
  * Node Name: `https://nginx/api/v1/me/practice-quizzes/2 ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes/2%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/me/practice-quizzes/2 (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes/2%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/me/practice-quizzes/2 (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes/2/submit
  * Node Name: `https://nginx/api/v1/me/practice-quizzes/2/submit ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes/2/submit
  * Node Name: `https://nginx/api/v1/me/practice-quizzes/2/submit ()({answers:[{question_id,option}]})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes/2/submit%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/me/practice-quizzes/2/submit (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo c8dzqbowsppl...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes/2/submit%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `https://nginx/api/v1/me/practice-quizzes/2/submit (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo c8dzqbowspplihduxz49',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/me/practice-quizzes/2/submit/
  * Node Name: `https://nginx/api/v1/me/practice-quizzes/2/submit/ ()({answers:[{question_id,option}]})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/computeMetadata/v1/
  * Node Name: `https://nginx/computeMetadata/v1/ ()({title,content,position})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/latest/meta-data/
  * Node Name: `https://nginx/latest/meta-data/ ()({title,content,position})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/metadata/instance
  * Node Name: `https://nginx/metadata/instance ()({title,content,position})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/metadata/v1
  * Node Name: `https://nginx/metadata/v1 ()({title,content,position})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/opc/v1/instance/
  * Node Name: `https://nginx/opc/v1/instance/ ()({title,content,position})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/opc/v2/instance/
  * Node Name: `https://nginx/opc/v2/instance/ ()({title,content,position})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/openstack/latest/meta_data.json
  * Node Name: `https://nginx/openstack/latest/meta_data.json ()({title,content,position})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/2
  * Node Name: `https://nginx/api/v1/admin/courses/2 ()({title,description,passing_score,published})`
  * Method: `PUT`
  * Parameter: ``
  * Attack: ``
  * Evidence: `409`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/2
  * Node Name: `https://nginx/api/v1/admin/courses/2 ()({title,description,passing_score,published})`
  * Method: `PUT`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/2/
  * Node Name: `https://nginx/api/v1/admin/courses/2/ ()({title,description,passing_score,published})`
  * Method: `PUT`
  * Parameter: ``
  * Attack: ``
  * Evidence: `409`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/2
  * Node Name: `https://nginx/api/v1/admin/lessons/2 ()({title,content,position})`
  * Method: `PUT`
  * Parameter: ``
  * Attack: ``
  * Evidence: `409`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/2
  * Node Name: `https://nginx/api/v1/admin/lessons/2 ()({title,content,position})`
  * Method: `PUT`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/2/
  * Node Name: `https://nginx/api/v1/admin/lessons/2/ ()({title,content,position})`
  * Method: `PUT`
  * Parameter: ``
  * Attack: ``
  * Evidence: `409`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/questions/2
  * Node Name: `https://nginx/api/v1/admin/questions/2 ()({prompt,options:[],correct_option,position})`
  * Method: `PUT`
  * Parameter: ``
  * Attack: ``
  * Evidence: `409`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/questions/2
  * Node Name: `https://nginx/api/v1/admin/questions/2 ()({prompt,options:[],correct_option,position})`
  * Method: `PUT`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/questions/2/
  * Node Name: `https://nginx/api/v1/admin/questions/2/ ()({prompt,options:[],correct_option,position})`
  * Method: `PUT`
  * Parameter: ``
  * Attack: ``
  * Evidence: `409`
  * Other Info: ``


Instances: 306

### Solution



### Reference



#### CWE Id: [ 388 ](https://cwe.mitre.org/data/definitions/388.html)


#### WASC Id: 20

#### Source ID: 4

### [ Re-examine Cache-control Directives ](https://www.zaproxy.org/docs/alerts/10015/)



##### Informational (Low)

### Description

The cache-control header has not been set properly or is missing, allowing the browser and proxies to cache content. For static assets like css, js, or image files this might be intended, however, the resources should be reviewed to ensure that no sensitive content will be cached.

* URL: https://nginx/api/v1/admin/courses/2
  * Node Name: `https://nginx/api/v1/admin/courses/2`
  * Method: `GET`
  * Parameter: `cache-control`
  * Attack: ``
  * Evidence: `no-store`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses/2/lessons%3Flimit=20&offset=0
  * Node Name: `https://nginx/api/v1/admin/courses/2/lessons (limit,offset)`
  * Method: `GET`
  * Parameter: `cache-control`
  * Attack: ``
  * Evidence: `no-store`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/2
  * Node Name: `https://nginx/api/v1/admin/lessons/2`
  * Method: `GET`
  * Parameter: `cache-control`
  * Attack: ``
  * Evidence: `no-store`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/lessons/2/questions%3Flimit=20&offset=0
  * Node Name: `https://nginx/api/v1/admin/lessons/2/questions (limit,offset)`
  * Method: `GET`
  * Parameter: `cache-control`
  * Attack: ``
  * Evidence: `no-store`
  * Other Info: ``
* URL: https://nginx/api/v1/admin/questions/2
  * Node Name: `https://nginx/api/v1/admin/questions/2`
  * Method: `GET`
  * Parameter: `cache-control`
  * Attack: ``
  * Evidence: `no-store`
  * Other Info: ``

Instances: Systemic


### Solution

For secure content, ensure the cache-control HTTP header is set with "no-cache, no-store, must-revalidate". If an asset should be cached consider setting the directives "public, max-age, immutable".

### Reference


* [ https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html#web-content-caching ](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html#web-content-caching)
* [ https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cache-Control ](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cache-Control)
* [ https://grayduck.mn/2021/09/13/cache-control-recommendations/ ](https://grayduck.mn/2021/09/13/cache-control-recommendations/)


#### CWE Id: [ 525 ](https://cwe.mitre.org/data/definitions/525.html)


#### WASC Id: 13

#### Source ID: 3

### [ User Agent Fuzzer ](https://www.zaproxy.org/docs/alerts/10104/)



##### Informational (Medium)

### Description

Check for differences in response based on fuzzed User Agent (eg. mobile sites, access as a Search Engine Crawler). Compares the response statuscode and the hashcode of the response body with the original response.

* URL: https://nginx/api/v1/admin/courses
  * Node Name: `https://nginx/api/v1/admin/courses ()({title,description,passing_score})`
  * Method: `POST`
  * Parameter: `Header User-Agent`
  * Attack: `Mozilla/4.0 (compatible; MSIE 6.0; Windows NT 5.1)`
  * Evidence: ``
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses
  * Node Name: `https://nginx/api/v1/admin/courses ()({title,description,passing_score})`
  * Method: `POST`
  * Parameter: `Header User-Agent`
  * Attack: `Mozilla/4.0 (compatible; MSIE 7.0; Windows NT 6.0)`
  * Evidence: ``
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses
  * Node Name: `https://nginx/api/v1/admin/courses ()({title,description,passing_score})`
  * Method: `POST`
  * Parameter: `Header User-Agent`
  * Attack: `Mozilla/4.0 (compatible; MSIE 8.0; Windows NT 6.1)`
  * Evidence: ``
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses
  * Node Name: `https://nginx/api/v1/admin/courses ()({title,description,passing_score})`
  * Method: `POST`
  * Parameter: `Header User-Agent`
  * Attack: `Mozilla/5.0 (Windows NT 10.0; Trident/7.0; rv:11.0) like Gecko`
  * Evidence: ``
  * Other Info: ``
* URL: https://nginx/api/v1/admin/courses
  * Node Name: `https://nginx/api/v1/admin/courses ()({title,description,passing_score})`
  * Method: `POST`
  * Parameter: `Header User-Agent`
  * Attack: `Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/75.0.3739.0 Safari/537.36 Edg/75.0.109.0`
  * Evidence: ``
  * Other Info: ``

Instances: Systemic


### Solution



### Reference


* [ https://owasp.org/www-project-web-security-testing-guide/ ](https://owasp.org/www-project-web-security-testing-guide/)



#### Source ID: 1


