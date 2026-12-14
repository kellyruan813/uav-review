# Abstract

Growing demands for efficient and precise agricultural operations have stimulated increasing interest in automation technologies in modern agriculture. In this context, agricultural unmanned aerial vehicles (UAVs) have attracted increasing attention as platforms for performing a wide range of agricultural operations. Agricultural UAVs can be used for a variety of agricultural operations, including spraying, seeding, fertilization, pollination, pruning and harvesting. The diversity of agricultural operations, reflected in their operational modes, payload requirements, and physical interaction characteristics, imposes different requirements on UAV configuration design and control strategies. To meet the diverse requirements of agricultural operations, it is necessary to investigate UAV configuration design, kinematic modeling, and intelligent control methods tailored to specific tasks. This review aims to provide a systematic overview of recent advances in configuration design and kinematic modeling, as well as intelligent control of agricultural UAVs, compare existing approaches in terms of their characteristics and applicability, and identify major challenges and future research directions.

# 1 Introduction

## 1.1 Background and Development of Agricultural UAVs

Agricultural production is facing increasing demands for higher productivity, improved operational efficiency, and more precise resource utilization (Vishnoi and Goel, 2024; Adel et al., 2026; Gebbers and Adamchuk, 2010). However, many agricultural operations remain labor-intensive, requiring substantial time and manual effort, particularly in large-scale farming and tasks involving repeated or specialized interventions (Fountas et al., 2020; Zahid et al., 2021; Xu et al., 2026). The development of automated agricultural equipment has therefore become increasingly important for improving production efficiency and sustainability (Papadopoulos et al., 2024; Balafoutis et al., 2017).

Unmanned aerial vehicles (UAVs) have emerged as promising platforms for agricultural operations because of their aerial mobility, operational flexibility, and ability to access areas that are difficult to reach using conventional ground-based machinery (Mogili and Deepak, 2018; Rejeb et al., 2022). Their capacity to carry different payloads and integrate onboard operation mechanisms also enables them to perform a variety of agricultural tasks (Kim et al., 2019; Ruggiero et al., 2018). Early agricultural applications of UAVs were dominated by remote sensing and crop monitoring (Zhang and Kovacs, 2012; Debnath et al., 2024). With advances in platform design, payload integration, and autonomous flight control, their use has gradually been extended to operational tasks, most notably crop protection spraying (Lan et al., 2017). Remote sensing and monitoring applications fall outside the scope of this review, which focuses on UAVs that perform agricultural operations and on the system-level requirements that these operations impose.

In addition to conventional material-delivery operations, emerging agricultural UAV systems are being developed for tasks involving direct physical interaction with crops and agricultural objects, such as pruning and harvesting (Molina and Hirai, 2017; Kumar and Behera, 2024). This expansion introduces different operational requirements for aerial platforms and their onboard mechanisms, extending the role of agricultural UAVs from material-delivery platforms to more versatile aerial robotic systems (Ollero et al., 2022).

## 1.2 Agricultural Operation Tasks and Their Different Requirements

Agricultural UAVs are increasingly being investigated for production tasks including pesticide spraying, aerial seeding, fertilizer application, artificial pollination, pruning, and crop harvesting (Rejeb et al., 2022). Although these operations share an aerial platform, they differ in their targets, execution processes, and functional requirements (Ollero et al., 2022; Taseer and Han, 2024). Crop protection, seeding, and fertilization generally involve delivering or distributing materials over crops or agricultural land. Their performance is therefore evaluated mainly in terms of application-rate accuracy and deposition uniformity (Taseer and Han, 2024; Sizemore et al., 2026; Chen et al., 2026). These operations place demands on payload capacity, flight stability, operating height, and coverage efficiency, which affect material distribution (Zhang et al., 2021; Wang et al., 2026). By contrast, pruning and harvesting often require direct physical interaction with plant structures or agricultural objects. These tasks require accurate end-effector positioning, contact-force regulation, and compensation for reaction forces (Molina and Hirai, 2017; Kumar and Behera, 2024).

However, the interaction mode cannot always be determined from the task name alone. Pollination, for example, may involve spraying or distributing pollen-containing materials (Karimi and Zeraatkar, 2016; Liu et al., 2023), or localized, potentially contact-based methods (Chechetka et al., 2017; Yang and Miyako, 2020). Thus, the interaction mode depends on the specific implementation rather than on the task category alone (Fontani et al., 2025). The same platform may even support more than one mode: the Druid Drone carries interchangeable modules for canopy spraying as well as for contact-based sampling and cutting (Krasylenko et al., 2023), and a single weeding implement can combine mechanical stem damage with targeted herbicide application (Li et al., 2026). Agricultural operations can therefore be broadly classified by execution mode into non-contact material-delivery operations and physical-interaction operations, while recognizing that certain tasks may involve both.

These differences translate into distinct requirements for UAV system design and operation. Material-delivery tasks emphasize payload accommodation and stable, efficient flight, whereas physical-interaction tasks additionally require sufficient operational workspace, precise end-effector motion, and contact-force management. These requirements influence the selection and integration of aerial platforms and onboard mechanisms, the motion capabilities of the resulting systems, and the control strategies needed for stable task execution (Ollero et al., 2022; Ju et al., 2022; Bechar and Vigneault, 2016).

## 1.3 Key Technical Challenges in Agricultural UAV Systems

The distinct functional requirements of agricultural operations translate into several technical challenges in the design and implementation of agricultural UAV systems. These challenges are mainly associated with configuration design, kinematic modeling, and intelligent control, which are closely interconnected in determining the overall operational capabilities of the system (Kim et al., 2019; Ollero et al., 2022).

First, the configuration of the aerial platform and the integration of onboard operation mechanisms must be adapted to the requirements of different agricultural tasks. For non-contact operations, such as pesticide spraying, the UAV needs to accommodate material payloads and operation equipment while maintaining sufficient flight stability and operational efficiency (Ahmed et al., 2022; Sun et al., 2024; Barcelos et al., 2024). In contrast, tasks involving physical interaction may require task-specific mechanisms, such as manipulators, grippers, cutting tools, or other specialized end-effectors (Molina and Hirai, 2017; Kumar and Behera, 2024). The degrees of freedom, structural arrangement, and mounting position of these mechanisms influence payload distribution, operational workspace, and accessibility to target objects (Suarez et al., 2018; Rong and Chou, 2024; Sumathy et al., 2023). Configuration design must therefore balance the flight capabilities of the aerial platform with the functional requirements of the onboard operation mechanism.

Second, the integration of operation mechanisms with aerial platforms introduces complex motion relationships that must be accurately described through kinematic modeling (Bonyan Khamseh et al., 2018; Orsag et al., 2017). The position and orientation of an end-effector relative to a target depend not only on the motion of the onboard mechanism but also on the position and attitude of the UAV itself (Kim et al., 2016; Bodie et al., 2021). Consequently, the reachable workspace and positioning accuracy of the operation mechanism are influenced by the combined motion of the aerial platform and the onboard mechanism. This issue becomes particularly important for systems with robotic arms, parallel mechanisms, or specialized aerial configurations, in which the structural arrangement and degrees of freedom determine the achievable motion and operational workspace (Ryll et al., 2015; Franchi et al., 2018; Allenspach et al., 2020; Bensalah et al., 2025). Appropriate kinematic models are therefore essential for analyzing motion constraints, evaluating reachability, and planning coordinated movements during agricultural operations.

Third, agricultural operation UAVs must maintain reliable flight and operation performance under varying payload conditions and external disturbances, which presents challenges for dynamic modeling and intelligent control (Saeed et al., 2023). Changes in payload mass and center of gravity may alter the dynamic characteristics of the aerial platform (Saeed et al., 2023; Barawkar et al., 2022). In addition, wind disturbances and rotor downwash can affect flight stability and material distribution performance (Wang et al., 2021; Guo et al., 2020). For tasks involving physical interaction, the forces and torques generated during contact may further disturb the position and attitude of the UAV, requiring coordinated control of the aerial platform and operation mechanism (Ruggiero et al., 2018; Zhong et al., 2025). These factors highlight the need for control strategies capable of maintaining flight stability, compensating for disturbances, and coordinating platform motion with task execution (Hu et al., 2023; Liang et al., 2023; Yago Nieto and Colombo, 2024).

## 1.4 Research Gap and Objectives of This Review

Several review studies have examined agricultural UAVs and their applications in precision agriculture and smart farming (Makam et al., 2024; Komatineni et al., 2024; Rejeb et al., 2022). More focused reviews have addressed UAV-based agricultural spraying, covering application technologies, droplet deposition, spray drift, and variable-rate application (Chen et al., 2021; Chen et al., 2022; Taseer and Han, 2024; Kartal et al., 2025). These studies provide valuable insights into agricultural applications and operational performance, but their discussions are mainly centered on general agricultural applications or specific tasks, with less emphasis on how diverse task requirements determine system-level design choices.

In parallel, aerial manipulation has been extensively reviewed in the broader field of aerial robotics. Existing reviews have addressed the integration of aerial platforms and manipulation mechanisms, together with their configuration design, modeling, and control methods (Bonyan Khamseh et al., 2018; Ruggiero et al., 2018; Meng et al., 2020). Recent studies have further examined cooperative aerial manipulation and physical interaction capabilities (Barakou et al., 2024; Zhong et al., 2025). These works provide important foundations for understanding aerial robotic systems; however, they are not specifically organized around the functional requirements and execution characteristics of agricultural operations.

Consequently, the relationships between diverse agricultural task requirements and the corresponding choices of UAV configurations, kinematic modeling methods, and intelligent control strategies have not been sufficiently synthesized from a unified task-oriented perspective. To address this gap, this review examines agricultural operation UAVs by linking task characteristics and functional requirements to system configuration, kinematic modeling, and intelligent control. It first analyzes the requirements of different agricultural operations, then reviews configuration designs and kinematic modeling methods, followed by intelligent control strategies. Finally, it discusses the interrelationships among these aspects to identify key technical challenges and future research directions.The overall scope and task-oriented analytical framework of this review are illustrated in Fig. 1, highlighting the relationships between agricultural operation requirements, UAV system design, and operational performance.

![Fig. 1](fig1.jpg)

Fig. 1. Overall scope and task-oriented analytical framework of this review. (A) Agricultural operation tasks, which include material-delivery tasks (spraying, seeding and fertilization), physical-interaction tasks (pruning and harvesting), and implementation-dependent tasks; (B) task characteristics and requirements associated with these operations; (C) agricultural UAV system design, comprising configuration design, kinematic modeling, and intelligent control; and (D) material-delivery performance, physical-interaction performance, and overall system performance. The task-feedback loop connects the achieved performance back to the task requirements.

# References

Adel, A., Pullanagari, R., Alani, N. H. S., Al-Rawi, M., Fouzia, S., Berger, B., 2026. Drones-of-the-Future in Agriculture 5.0 – Automation, integration, and optimisation. Agricultural Systems 231, 104543. https://doi.org/10.1016/j.agsy.2025.104543

Ahmed, S., Xin, H., Faheem, M., Qiu, B., 2022. Stability analysis of a sprayer UAV with a liquid tank with different outer shapes and inner structures. Agriculture 12, 379. https://doi.org/10.3390/agriculture12030379

Allenspach, M., Bodie, K., Brunner, M., Rinsoz, L., Taylor, Z., Kamel, M., Siegwart, R., Nieto, J., 2020. Design and optimal control of a tiltrotor micro-aerial vehicle for efficient omnidirectional flight. The International Journal of Robotics Research 39, 1305–1325. https://doi.org/10.1177/0278364920943654

Balafoutis, A., Beck, B., Fountas, S., Vangeyte, J., van der Wal, T., Soto, I., Gómez-Barbero, M., Barnes, A., Eory, V., 2017. Precision agriculture technologies positively contributing to GHG emissions mitigation, farm productivity and economics. Sustainability 9, 1339. https://doi.org/10.3390/su9081339

Barakou, S. C., Tzafestas, C. S., Valavanis, K. P., 2024. A review of real-time implementable cooperative aerial manipulation systems. Drones 8, 196. https://doi.org/10.3390/drones8050196

Barawkar, S., Kumar, M., Bolender, M., 2022. Adaptive control of a UAV with continuously time varying center of gravity. IFAC-PapersOnLine 55, 270–275. https://doi.org/10.1016/j.ifacol.2022.11.196

Barcelos, C. O., Fagundes-Júnior, L. A., Mendes, A. L. C., Gandolfo, D. C., Brandão, A. S., 2024. Integration of payload sensors to enhance UAV-based spraying. Drones 8, 490. https://doi.org/10.3390/drones8090490

Bechar, A., Vigneault, C., 2016. Agricultural robots for field operations: Concepts and components. Biosystems Engineering 149, 94–111. https://doi.org/10.1016/j.biosystemseng.2016.06.014

Bensalah, C., Mokhtari, M. R., Choukchou Braham, A., 2025. A new approach for solving the aerial manipulator inverse kinematics. Journal of the Franklin Institute 362, 107912. https://doi.org/10.1016/j.jfranklin.2025.107912

Bodie, K., Tognon, M., Siegwart, R., 2021. Dynamic end effector tracking with an omnidirectional parallel aerial manipulator. IEEE Robotics and Automation Letters 6, 8165–8172. https://doi.org/10.1109/LRA.2021.3101864

Bonyan Khamseh, H., Janabi-Sharifi, F., Abdessameud, A., 2018. Aerial manipulation—A literature survey. Robotics and Autonomous Systems 107, 221–235. https://doi.org/10.1016/j.robot.2018.06.012

Chechetka, S. A., Yu, Y., Tange, M., Miyako, E., 2017. Materially engineered artificial pollinators. Chem 2, 224–239. https://doi.org/10.1016/j.chempr.2017.01.008

Chen, H., Lan, Y., Fritz, B. K., Hoffmann, W. C., Liu, S., 2021. Review of agricultural spraying technologies for plant protection using unmanned aerial vehicle (UAV). International Journal of Agricultural and Biological Engineering 14, 38–49. https://doi.org/10.25165/j.ijabe.20211401.5714

Chen, P., Douzals, J. P., Lan, Y., Cotteux, E., Delpuech, X., Pouxviel, G., Zhan, Y., 2022. Characteristics of unmanned aerial spraying systems and related spray drift: A review. Frontiers in Plant Science 13, 870956. https://doi.org/10.3389/fpls.2022.870956

Chen, X., Zhang, R., Ding, C., Zhang, W., Hu, P., Chao, Y., Chen, L., 2026. Spreading uniformity and parameter optimization of multi-rotor UAVs for granular fertilizer application. Agronomy 16, 662. https://doi.org/10.3390/agronomy16060662

Debnath, D., Vanegas, F., Sandino, J., Hawary, A. F., Gonzalez, F., 2024. A review of UAV path-planning algorithms and obstacle avoidance methods for remote sensing applications. Remote Sensing 16, 4019. https://doi.org/10.3390/rs16214019

Fontani, M., Luglio, S. M., Gagliardi, L., Peruzzi, A., Frasconi, C., Raffaelli, M., Fontanelli, M., 2025. A systematic review of 59 field robots for agricultural tasks: Applications, trends, and future directions. Agronomy 15, 2185. https://doi.org/10.3390/agronomy15092185

Fountas, S., Mylonas, N., Malounas, I., Rodias, E., Hellmann Santos, C., Pekkeriet, E., 2020. Agricultural robotics for field operations. Sensors 20, 2672. https://doi.org/10.3390/s20092672

Franchi, A., Carli, R., Bicego, D., Ryll, M., 2018. Full-pose tracking control for aerial robotic systems with laterally bounded input force. IEEE Transactions on Robotics 34, 534–541. https://doi.org/10.1109/TRO.2017.2786734

Gebbers, R., Adamchuk, V. I., 2010. Precision agriculture and food security. Science 327, 828–831. https://doi.org/10.1126/science.1183899

Guo, Q., Zhu, Y., Tang, Y., Hou, C., He, Y., Zhuang, J., Zheng, Y., Luo, S., 2020. CFD simulation and experimental verification of the spatial and temporal distributions of the downwash airflow of a quad-rotor agricultural UAV in hover. Computers and Electronics in Agriculture 172, 105343. https://doi.org/10.1016/j.compag.2020.105343

Hu, A., Xu, M., Wang, H., Liang, X., Castaneda, H., 2023. Vision-Based Hierarchical Impedance Control of an Aerial Manipulator. IEEE Transactions on Industrial Electronics 70, 7014–7022. https://doi.org/10.1109/TIE.2022.3203755

Ju, C., Kim, J., Seol, J., Son, H. I., 2022. A review on multirobot systems in agriculture. Computers and Electronics in Agriculture 202, 107336. https://doi.org/10.1016/j.compag.2022.107336

Karimi, H. R., Zeraatkar, H., 2016. Effects of artificial pollination using pollen suspension spray on nut and kernel quality of pistachio cultivar Owhadi. International Journal of Fruit Science 16, 171–181. https://doi.org/10.1080/15538362.2015.1102673

Kartal, M. R., Ignatyev, D., Zolotas, A., 2025. Comprehensive review of agriculture spraying UAVs challenges and advances: Modelling and control. The Aeronautical Journal 129, 2859–2879. https://doi.org/10.1017/aer.2025.10031

Kim, J., Kim, S., Ju, C., Son, H. I., 2019. Unmanned aerial vehicles in agriculture: A review of perspective of platform, control, and applications. IEEE Access 7, 105100–105115. https://doi.org/10.1109/ACCESS.2019.2932119

Kim, S., Seo, H., Choi, S., Kim, H. J., 2016. Vision-guided aerial manipulation using a multirotor with a robotic arm. IEEE/ASME Transactions on Mechatronics 21, 1912–1923. https://doi.org/10.1109/TMECH.2016.2523602

Komatineni, B. K., Makam, S., Meena, S. S., 2024. A comprehensive review of the functionality and applications of unmanned aerial vehicles (UAVs) in the realm of agriculture. Journal of Electrical Systems and Information Technology 11, 57. https://doi.org/10.1186/s43067-024-00184-8

Krasylenko, Y., Rydlo, K., Atamas, N., Sosnovsky, Y., Horielov, O., Maceček, I., Šamajová, O., Ovečka, M., Takáč, T., Šamaj, J., 2023. Druid Drone—A portable unmanned aerial vehicle with a multifunctional manipulator for forest canopy and mistletoe research and management. Methods in Ecology and Evolution 14, 1416–1423. https://doi.org/10.1111/2041-210X.14058

Kumar, A., Behera, L., 2024. Design, localization, perception, and control for GPS-denied autonomous aerial grasping and harvesting. IEEE Robotics and Automation Letters 9, 3538–3545. https://doi.org/10.1109/LRA.2024.3366015

Lan, Y., Chen, S., Fritz, B. K., 2017. Current status and future trends of precision agricultural aviation technologies. International Journal of Agricultural and Biological Engineering 10, 1–17.

Li, H., Li, C., Chai, J., Wang, L., Yang, Z., Yuan, Y., Cheng, S., 2026. Design and experimental validation of a weeding device integrating weed stem damage and targeted herbicide application. Agronomy 16, 151. https://doi.org/10.3390/agronomy16020151

Liang, J., Chen, Y., Lai, N., He, B., 2023. Robust Observer-based Trajectory Tracking Control for Unmanned Aerial Manipulator. International Journal of Control, Automation and Systems 21, 616–629. https://doi.org/10.1007/s12555-021-0829-y

Liu, L., Liu, Z., Han, H., Jiang, Y., He, X., Liu, Y., Wang, D., Guo, X., Liang, Z., 2023. Influence of different liquid spray pollination parameters on pollen activity of fruit trees—Pear liquid spray pollination as an example. Horticulturae 9, 350. https://doi.org/10.3390/horticulturae9030350

Makam, S., Komatineni, B. K., Meena, S. S., Meena, U., 2024. Unmanned aerial vehicles (UAVs): an adoptable technology for precise and smart farming. Discover Internet of Things 4, 12. https://doi.org/10.1007/s43926-024-00066-5

Meng, X., He, Y., Han, J., 2020. Survey on Aerial Manipulator: System, Modeling, and Control. Robotica 38, 1288–1317. https://doi.org/10.1017/S0263574719001450

Mogili, U. R., Deepak, B. B. V. L., 2018. Review on application of drone systems in precision agriculture. Procedia Computer Science 133, 502–509. https://doi.org/10.1016/j.procs.2018.07.063

Molina, J., Hirai, S., 2017. Aerial pruning mechanism, initial real environment test. Robotics and Biomimetics 4, 15. https://doi.org/10.1186/s40638-017-0073-3

Ollero, A., Tognon, M., Suarez, A., Lee, D., Franchi, A., 2022. Past, present, and future of aerial robotic manipulators. IEEE Transactions on Robotics 38, 626–645. https://doi.org/10.1109/TRO.2021.3084395

Orsag, M., Korpela, C., Bogdan, S., Oh, P., 2017. Dexterous aerial robots—Mobile manipulation using unmanned aerial systems. IEEE Transactions on Robotics 33, 1453–1466. https://doi.org/10.1109/TRO.2017.2750693

Papadopoulos, G., Arduini, S., Uyar, H., Psiroukis, V., Kasimati, A., Fountas, S., 2024. Economic and environmental benefits of digital agricultural technologies in crop production: A review. Smart Agricultural Technology 8, 100441. https://doi.org/10.1016/j.atech.2024.100441

Rejeb, A., Abdollahi, A., Rejeb, K., Treiblmaier, H., 2022. Drones in agriculture: A review and bibliometric analysis. Computers and Electronics in Agriculture 198, 107017. https://doi.org/10.1016/j.compag.2022.107017

Rong, Y., Chou, W., 2024. Design and control of an aerial manipulator with invariant center of gravity for physical interaction. Journal of Mechanisms and Robotics 16, 071001. https://doi.org/10.1115/1.4063368

Ruggiero, F., Lippiello, V., Ollero, A., 2018. Aerial manipulation: A literature review. IEEE Robotics and Automation Letters 3, 1957–1964. https://doi.org/10.1109/LRA.2018.2808541

Ryll, M., Bülthoff, H. H., Giordano, P. R., 2015. A novel overactuated quadrotor unmanned aerial vehicle: Modeling, control, and experimental validation. IEEE Transactions on Control Systems Technology 23, 540–556. https://doi.org/10.1109/TCST.2014.2330999

Saeed, A., Bhatti, A. I., Malik, F. M., 2023. LMIs-based LPV control of quadrotor with time-varying payload. Applied Sciences 13, 6553. https://doi.org/10.3390/app13116553

Sizemore, J., Virk, S., Gamble, A., Li, S., Price, A., 2026. Application rate accuracy and distribution uniformity of cover crop seeding with an unmanned aerial system (UAS). Applied Engineering in Agriculture 42, 93–103. https://doi.org/10.13031/aea.16548

Suarez, A., Jimenez-Cano, A. E., Vega, V. M., Heredia, G., Rodriguez-Castaño, A., Ollero, A., 2018. Design of a lightweight dual arm system for aerial manipulation. Mechatronics 50, 30–44. https://doi.org/10.1016/j.mechatronics.2018.01.005

Sumathy, V., Warier, R. R., Ghose, D., 2023. Effect of constraints and vertical wall interaction on workspace of a quadcopter manipulator system. Proceedings of the Institution of Mechanical Engineers, Part G: Journal of Aerospace Engineering 237, 3392–3412. https://doi.org/10.1177/09544100231193133

Sun, X., Cai, M., Niu, L., Wang, Q., Zhou, W., Tang, H., Wang, J., 2024. Numerical simulation analysis and experimental research on liquid sloshing in herbicide tank of the plant protection UAV. Computers and Electronics in Agriculture 227, 109532. https://doi.org/10.1016/j.compag.2024.109532

Taseer, A., Han, X., 2024. Advancements in variable rate spraying for precise spray requirements in precision agriculture using unmanned aerial spraying systems: A review. Computers and Electronics in Agriculture 219, 108841. https://doi.org/10.1016/j.compag.2024.108841

Vishnoi, S., Goel, R. K., 2024. Climate smart agriculture for sustainable productivity and healthy landscapes. Environmental Science & Policy 151, 103600. https://doi.org/10.1016/j.envsci.2023.103600

Wang, L., Xu, M., Hou, Q., Wang, Z., Lan, Y., Wang, S., 2021. Numerical verification on influence of multi-feature parameters to the downwash airflow field and operation effect of a six-rotor agricultural UAV in flight. Computers and Electronics in Agriculture 190, 106425. https://doi.org/10.1016/j.compag.2021.106425

Wang, X., Zhou, Z., Chen, B., Deng, K., Lin, J., 2026. Modeling the impact of multi-rotor UAV downwash on granular fertilizer distribution in precision agriculture. Computers and Electronics in Agriculture 243, 111389. https://doi.org/10.1016/j.compag.2025.111389

Xu, X., Geng, X., Liu, Z., Cao, G., Yuan, P., 2026. Does agricultural unmanned aerial vehicle use improve grain production efficiency? Evidence from rural China. Food Policy 144, 103196. https://doi.org/10.1016/j.foodpol.2026.103196

Yago Nieto, O., Colombo, L. J., 2024. Safe learning-based control for an aerial robot with manipulator arms. IFAC-PapersOnLine 58, 36–41. https://doi.org/10.1016/j.ifacol.2024.08.253

Yang, X., Miyako, E., 2020. Soap bubble pollination. iScience 23, 101188. https://doi.org/10.1016/j.isci.2020.101188

Zahid, A., Mahmud, M. S., He, L., Heinemann, P., Choi, D., Schupp, J., 2021. Technological advancements towards developing a robotic pruner for apple trees: A review. Computers and Electronics in Agriculture 189, 106383. https://doi.org/10.1016/j.compag.2021.106383

Zhang, C., Kovacs, J. M., 2012. The application of small unmanned aerial systems for precision agriculture: A review. Precision Agriculture 13, 693–712. https://doi.org/10.1007/s11119-012-9274-5

Zhang, S., Qiu, B., Xue, X., Sun, T., Gu, W., Zhou, F., Sun, X., 2021. Effects of crop protection unmanned aerial system flight speed, height on effective spraying width, droplet deposition and penetration rate, and control effect analysis on wheat aphids, powdery mildew, and head blight. Applied Sciences 11, 712. https://doi.org/10.3390/app11020712

Zhong, H., Liang, J., Chen, Y., Zhang, H., Mao, J., Wang, Y., 2025. Prototype, Modeling, and Control of Aerial Robots With Physical Interaction: A Review. IEEE Transactions on Automation Science and Engineering 22, 3528–3542. https://doi.org/10.1109/TASE.2024.3395658
