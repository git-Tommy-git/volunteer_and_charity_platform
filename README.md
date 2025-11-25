一个简单的基于python的志愿者和慈善平台，将志愿者与慈善组织联系起来。前端：html+css+js，后端：python(flask框架)，数据库：mysql。

界面很简洁，无任何炫技，适合刚学计算机专业的同学和刚入行计算机的人。由于代码简洁，也很适合自己往上增添、删除、修改自己想要的元素和功能，不影响其它界面和功能。
！！！所有后端代码全在app.py里面，所以代码行数大概一千行左右，但所有函数都按照管理员、志愿者、慈善机构分类，很容易自行分开。

1.志愿者浏览和注册机会。
2.慈善机构发布和管理项目。
3.管理员监督平台操作。

主要目标是简化志愿者协调和慈善活动管理，同时确保所有相关方都能获得用户友好的体验。以下是基本功能：
1.主页：主页介绍了该平台的使命和目的，为用户提供了可用志愿者机会和特色慈善机构的快速概述。它为用户了解平台和探索可用活动提供了一个受欢迎的入口点。用户可以通过单击这些事件来访问它们，每个事件都有一个名称、开始和结束日期/时间以及位置
2.登录/注册页面：此页面允许用户登录现有帐户或注册新帐户。志愿者可以创建个人资料，慈善机构可以注册发布活动并管理其组织详细信息，管理员应该有不同的登录页面。
管理员：
3.仪表板：提供统计数据概述，如志愿者注册数量和慈善活动。
4.用户管理页面：允许管理员查看、批准或暂停用户帐户（志愿者和慈善机构）。 
5.活动批准页面：在慈善活动公开发布之前对其进行审查和批准。
志愿者：
6.仪表板页面：显示志愿者活动的概述。它包括即将举行的活动、开始/结束时间和日期、贡献的小时数和最近的通知，提供志愿者进展和即将做出的承诺的摘要。
7.活动页面：显示所有可用志愿者机会的列表。志愿者可以按原因、地点、日期和时间过滤事件。可以单击每个事件以获取更多详细信息。
8.活动详情页面：提供有关特定志愿者活动的完整信息，包括活动描述、所需技能、日期和时间。它允许志愿者阅读完整的要求，如果他们想参加活动，可以注册。
9.我的事件页面：它列出了即将发生和过去的事件，以及状态更新（例如即将发生、已完成）。志愿者还可以看到慈善机构对这些活动所做的任何更新或更改。 
慈善机构：
10.慈善仪表板：慈善机构管理其活动的主要控制中心。它显示了所有即将举行的活动、志愿者报名和参与情况的概述，帮助慈善机构跟踪其志愿者计划的成功情况。
11.活动创建页面：允许慈善机构通过提供关键细节（如活动名称、描述、日期、地点和所需技能）创建新的志愿者活动。慈善机构还可以上传与活动相关的文件或其他资源。
12.活动管理页面：使慈善机构能够编辑或更新其发布活动的详细信息，例如调整参与者人数或更改活动日期。慈善机构还可以查看已报名参加每项活动的志愿者名单。
13.志愿者申请页面：此页面显示了申请慈善活动的志愿者名单。慈善机构可以审查每个志愿者的个人资料，并根据志愿者对活动的适合程度批准或拒绝他们的申请。





A simple Python based volunteer and charity platform that connects volunteers with charitable organizations. Front end: HTML+CSS+JS, Back end: Python (Flask framework), Database: MySQL.

The interface is very simple, without any flashy skills, suitable for students who have just started studying computer science and those who have just entered the computer industry. Due to its concise code, it is also suitable for users to add, delete, and modify the elements and functions they want without affecting other interfaces and functions.
！！！ All backend code is located in app.cy, so the code line count is about a thousand lines, but all functions are classified by administrator, volunteer, and charity organization, making it easy to separate them on their own.

1. Volunteer browsing and registration opportunities.
2. Charitable organizations publish and manage projects.
3. Administrators supervise platform operations.

The main goal is to simplify volunteer coordination and charity event management, while ensuring that all stakeholders have a user-friendly experience. The following are the basic functions:
1. Homepage: The homepage introduces the mission and purpose of the platform, providing users with a quick overview of available volunteer opportunities and featured charitable organizations. It provides a popular entry point for users to understand the platform and explore available activities. Users can access these events by clicking on them, each with a name, start and end date/time, and location
2. Login/Registration Page: This page allows users to log in to existing accounts or register for new accounts. Volunteers can create personal profiles, charitable organizations can register to publish activities and manage their organizational details, and administrators should have different login pages.
Administrator:
3. Dashboard: Provides an overview of statistical data, such as the number of volunteer registrations and charitable activities.
4. User Management Page: Allow administrators to view, approve, or suspend user accounts (volunteers and charities).  
5. Activity approval page: Review and approve charitable activities before they are publicly released.
volunteer:
6. Dashboard page: Display an overview of volunteer activities. It includes upcoming events, start/end times and dates, hours contributed, and recent notifications, providing a summary of volunteer progress and upcoming commitments.
7. Activity page: Display a list of all available volunteer opportunities. Volunteers can filter events by reason, location, date, and time. You can click on each event to get more detailed information.
8. Activity details page: Provides complete information about specific volunteer activities, including activity descriptions, required skills, dates, and times. It allows volunteers to read the complete requirements and register if they want to participate in the activity.
9. My Events page: It lists upcoming and past events, as well as status updates (such as upcoming, completed). Volunteers can also see any updates or changes made by charitable organizations to these activities.  
mission:
10. Charity Dashboard: The main control center for charitable organizations to manage their activities. It displays an overview of all upcoming events, volunteer registrations, and participation, helping charities track the success of their volunteer programs.
11. Activity creation page: Allow charitable organizations to create new volunteer activities by providing key details such as activity name, description, date, location, and required skills. Charitable organizations can also upload files or other resources related to their activities.
12. Event Management Page: Enables charitable organizations to edit or update detailed information about their published events, such as adjusting the number of participants or changing event dates. Charitable organizations can also view the list of volunteers who have registered for each activity.
13. Volunteer Application Page: This page displays the list of volunteers applying for charity activities. Charitable organizations can review the personal information of each volunteer and approve or reject their application based on their suitability for the activity.
