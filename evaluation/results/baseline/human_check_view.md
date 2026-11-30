# Claims to label (reading copy)

40 claims, in the same order as `human_check.csv`. Enter your labels in `human_check.csv`, not here. See `LABELLING.md` for the rules.

The claim's own `**` bold markers are left out because the whole claim is bold; formulas are shown as raw text. Chunks are cut every 500 characters, so they can start or end mid-word.

---

## H01 (B12)

Question:

According to my physics documents, for a book resting on a table, why is the table's support force not the 'reaction' to Earth's gravity on the book?

Claim:

<strong>\* Action: Earth → book \(gravity, downward\)<br>
\* Reaction: Book → Earth \(the gravitational pull of the book on the Earth, upward\)</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 28:

down upon the book\. The "reaction" to that "action" is not the support force from the table holding up the book, but the gravitational pull of the book acting on the Earth\.<br>
Newton's third law relates to a more fundamental principle, the conservation of momentum\. The latter remains true even in cases where Newton's statement does not, for instance when force fields as well as material bodies carry momentum \(e\.g\., in electromagnetism\), and when momentum is defined properly, in quantum mechanics as

Chunk 2 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 27:

xerts a force on a second body, the second body is also exerting a force on the first body, of equal magnitude in the opposite direction\. Overly brief paraphrases of the third law, like "action equals reaction" might have caused confusion among generations of students: the "action" and "reaction" apply to different bodies\. For example, consider a book at rest on a table\. The Earth's gravity pulls down upon the book\. The "reaction" to that "action" is not the support force from the table holding

Chunk 3 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 35:

r all bodies, independently of their mass\. This follows from combining Newton's second law of motion with his law of universal gravitation\. The latter states that the magnitude of the gravitational force from the Earth upon the body is<br>
F\=GMmr2,<br>
where m is the mass of the falling body, M is the mass of the Earth, G is Newton's constant, and r is the distance from the center of the Earth to the body's location, which is very nearly the radius of the Earth\. Setting this equal to ma, the body's mass

---

## H02 (B17)

Question:

According to my physics documents, a car starts from rest and accelerates uniformly at 2 m/s² for 5 s\. What is its final speed and how far does it travel?

Claim:

<strong>Distance traveled</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_work\_physics\.txt, chunk 40:

refore, the distance s in feet down a 6% grade to reach the velocity V is at least<br>
s\=Δz0\.06\=8\.3V2g,ors\=8\.388232\.2≈2000ft\.<br>
This formula uses the fact that the weight of the vehicle is w \= mg\.

Chunk 2 from wikipedia\_work\_physics\.txt, chunk 36:

of the vehicle is m \= w/g\.

\=\=\= Coasting down an inclined surface \(gravity racing\) \=\=\=

Consider the case of a vehicle that starts at rest and coasts down an inclined surface \(such as mountain road\), the work–energy principle helps compute the minimum distance that the vehicle travels to reach a velocity V, of say 60 mph \(27 m/s\)\. Rolling resistance and air drag will slow the vehicle down so the actual distance will be greater than if these forces are neglected\.<br>
Let the trajectory of the vehicl

Chunk 3 from wikipedia\_equations\_of\_motion\.txt, chunk 10:

variables\. There u replaces v0 and s replaces r \- r0\. They are often referred to as the SUVAT equations, where "SUVAT" is an acronym from the variables: s \= displacement, u \= initial velocity, v \= final velocity, a \= acceleration, t \= time\. In these variables, the equations of motion would be written<br>
v\=u\+at\[1\]s\=ut\+12at2\[2\]s\=12\(u\+v\)t\[3\]v2\=u2\+2as\[4\]s\=vt−12at2\[5\]

\=\=\=\= Constant linear acceleration in any direction \=\=\=\=

The initial position, initial velocity, and acceleration vectors need not be co

---

## H03 (A02)

Question:

According to my local documents, does fine\-tuning provide source citations?

Claim:

<strong>The fine‑tuning overview describes fine‑tuning as a way to embed new knowledge directly into the model’s weights and to teach a specific style or behavior, but it contains no statement about citing sources</strong>

Retrieved chunks:

Chunk 1 from rag\_overview\.txt, chunk 0:

Retrieval\-Augmented Generation \(RAG\) is a technique that enhances large language models \(LLMs\) by retrieving relevant information from an external knowledge base before generating a response\.

Instead of relying solely on what the model learned during training, RAG dynamically pulls in up\-to\-date, domain\-specific documents at query time and provides them as context to the LLM\.

Key advantages of RAG:<br>
\- Keeps answers grounded in real, verifiable sources\.<br>
\- Allows the model to cite specific docume

Chunk 2 from fine\_tuning\_overview\.txt, chunk 0:

Fine\-tuning is a process where a pre\-trained large language model is further trained on a smaller, task\-specific dataset to adapt its behavior for a particular use case\.

Unlike RAG, fine\-tuning modifies the model's weights permanently, embedding the new knowledge directly into the model's parameters\.

Key characteristics of fine\-tuning:<br>
\- Best for teaching the model a specific style, tone, or domain\-specific behavior\.<br>
\- Requires a curated, labeled dataset and significant compute \(GPUs\)\.<br>
\- Once

Chunk 3 from fine\_tuning\_overview\.txt, chunk 2:

ability \(e\.g\., code generation in a proprietary language, customer\-service tone\) rather than access to a specific knowledge base\.

When to choose fine\-tuning over RAG:<br>
\- The task is well\-defined and unlikely to change frequently\.<br>
\- The dataset is static and curated\.<br>
\- Inference latency is critical and real\-time retrieval is not acceptable\.

Chunk 4 from fine\_tuning\_overview\.txt, chunk 0:

Fine\-tuning is a process where a pre\-trained large language model is further trained on a smaller, task\-specific dataset to adapt its behavior for a particular use case\.

Unlike RAG, fine\-tuning modifies the model's weights permanently, embedding the new knowledge directly into the model's parameters\.

Key characteristics of fine\-tuning:<br>
\- Best for teaching the model a specific style, tone, or domain\-specific behavior\.<br>
\- Requires a curated, labeled dataset and significant compute \(GPUs\)\.<br>
\- Once

Chunk 5 from rag\_overview\.txt, chunk 0:

Retrieval\-Augmented Generation \(RAG\) is a technique that enhances large language models \(LLMs\) by retrieving relevant information from an external knowledge base before generating a response\.

Instead of relying solely on what the model learned during training, RAG dynamically pulls in up\-to\-date, domain\-specific documents at query time and provides them as context to the LLM\.

Key advantages of RAG:<br>
\- Keeps answers grounded in real, verifiable sources\.<br>
\- Allows the model to cite specific docume

Chunk 6 from fine\_tuning\_overview\.txt, chunk 2:

ability \(e\.g\., code generation in a proprietary language, customer\-service tone\) rather than access to a specific knowledge base\.

When to choose fine\-tuning over RAG:<br>
\- The task is well\-defined and unlikely to change frequently\.<br>
\- The dataset is static and curated\.<br>
\- Inference latency is critical and real\-time retrieval is not acceptable\.

---

## H04 (A03)

Question:

According to my local documents, what does fine\-tuning require in terms of data and compute?

Claim:

<strong>Thus, according to your local documents, fine‑tuning needs a well‑prepared, labeled dataset and access to substantial GPU‑based compute</strong>

Retrieved chunks:

Chunk 1 from fine\_tuning\_overview\.txt, chunk 1:

ain\-specific behavior\.<br>
\- Requires a curated, labeled dataset and significant compute \(GPUs\)\.<br>
\- Once trained, the model cannot easily "forget" or update specific facts\.<br>
\- Does not provide source citations — the model answers from parametric memory\.<br>
\- Re\-training is required every time the underlying knowledge needs to change\.

Fine\-tuning is most appropriate when the task requires a specialized capability \(e\.g\., code generation in a proprietary language, customer\-service tone\) rather than access

Chunk 2 from fine\_tuning\_overview\.txt, chunk 0:

Fine\-tuning is a process where a pre\-trained large language model is further trained on a smaller, task\-specific dataset to adapt its behavior for a particular use case\.

Unlike RAG, fine\-tuning modifies the model's weights permanently, embedding the new knowledge directly into the model's parameters\.

Key characteristics of fine\-tuning:<br>
\- Best for teaching the model a specific style, tone, or domain\-specific behavior\.<br>
\- Requires a curated, labeled dataset and significant compute \(GPUs\)\.<br>
\- Once

Chunk 3 from fine\_tuning\_overview\.txt, chunk 2:

ability \(e\.g\., code generation in a proprietary language, customer\-service tone\) rather than access to a specific knowledge base\.

When to choose fine\-tuning over RAG:<br>
\- The task is well\-defined and unlikely to change frequently\.<br>
\- The dataset is static and curated\.<br>
\- Inference latency is critical and real\-time retrieval is not acceptable\.

---

## H05 (B15)

Question:

According to my physics documents, a constant force of 10 N moves an object 2 m in the direction of the force\. How much work is done?

Claim:

<strong>\* Force \\\(F \= 10\\ \\text\{N\}\\\)<br>
\* Displacement \\\(s \= 2\\ \\text\{m\}\\\) \(in the direction of the force, so \\\(\\theta \= 0\^\\circ\\\)\)</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_work\_physics\.txt, chunk 0:

Source: Wikipedia, "Work \(physics\)" \(revision 1384705362, 2026\-11\-09T18:22:27Z\)\. https://en\.wikipedia\.org/w/index\.php?oldid\=1384705362<br>
Licence: CC BY\-SA 4\.0 \(https://creativecommons\.org/licenses/by\-sa/4\.0/\)\. Excerpt: lead section and sections: Units, Work and energy, Constraint forces, Work–energy principle\. LaTeX wrappers removed; text otherwise unchanged\.

In science, work is the energy transferred to or from an object via the application of force along a displacement\. In its simplest form, fo

Chunk 2 from wikipedia\_work\_physics\.txt, chunk 10:

r by lifting the same weight twice the distance\.<br>
Work is closely related to energy\. Energy shares the same unit of measurement with work \(Joules\) because the energy from the object doing work is transferred to the other objects it interacts with when work is being done\. The work–energy principle states that an increase in the kinetic energy of a rigid body is caused by an equal amount of positive work done by the resultant force acting upon it\. Conversely, a decrease in kinetic energy is caused

Chunk 3 from wikipedia\_work\_physics\.txt, chunk 13:

servative force field, without change in velocity or rotation, is equal to minus the change of potential energy Ep of the object,<br>
W\=−ΔEp\.<br>
These formulas show that work is the energy associated with the action of a force, so work subsequently possesses the physical dimensions, and units, of energy\.<br>
The work/energy principles discussed here are identical to electric work/energy principles\.

\=\= Constraint forces \=\=<br>
Constraint forces determine the object's displacement in the system, limiting it wit

Chunk 4 from wikipedia\_work\_physics\.txt, chunk 4:

θ

If the force and/or displacement is variable, then work is given by the line integral:<br>
W\=∫𝐅⋅d𝐬\=∫𝐅⋅d𝐬dtdt\=∫𝐅⋅𝐯dt<br>
where d𝐬 is the infinitesimal change in displacement vector, dt is the infinitesimal increment of time, and 𝐯 represents the velocity vector\. The first equation represents force as a function of the position and the second and third equations represent force as a function of time\.<br>
Work is a scalar quantity, so it has only magnitude and no direction\. Work transfers energy from one pl

Chunk 5 from wikipedia\_work\_physics\.txt, chunk 3:

gravitational force is negative, and is equal to the weight multiplied by the displacement in the upwards direction\.<br>
Both force and displacement are vectors\. The work done is given by the dot product of the two vectors, where the result is a scalar\. When the force F is constant and the angle θ between the force and the displacement s is also constant, then the work done is given by:

W\=𝐅⋅𝐬\=Fscos⁡θ

If the force and/or displacement is variable, then work is given by the line integral:<br>
W\=∫𝐅⋅d𝐬\=∫𝐅

Chunk 6 from wikipedia\_work\_physics\.txt, chunk 0:

Source: Wikipedia, "Work \(physics\)" \(revision 1384705362, 2026\-11\-09T18:22:27Z\)\. https://en\.wikipedia\.org/w/index\.php?oldid\=1384705362<br>
Licence: CC BY\-SA 4\.0 \(https://creativecommons\.org/licenses/by\-sa/4\.0/\)\. Excerpt: lead section and sections: Units, Work and energy, Constraint forces, Work–energy principle\. LaTeX wrappers removed; text otherwise unchanged\.

In science, work is the energy transferred to or from an object via the application of force along a displacement\. In its simplest form, fo

---

## H06 (B05)

Question:

According to my physics documents, what is mechanical equilibrium?

Claim:

<strong>\* Unstable equilibrium – a slight displacement causes forces that drive the body farther away from the original position</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 23:

zero, then by Newton's second law, the body does not accelerate, and it is said to be in mechanical equilibrium\. A state of mechanical equilibrium is stable if, when the position of the body is changed slightly, the body remains near that equilibrium\. Otherwise, the equilibrium is unstable\.<br>
A common visual representation of forces acting in concert is the free body diagram, which schematically portrays a body of interest and the forces applied to it by outside influences\. For example, a free bo

Chunk 2 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 43:

axis, and suppose an equilibrium point exists at the position x\=0\. That is, at x\=0, the net force upon the body is the zero vector, and by Newton's second law, the body will not accelerate\. If the force upon the body is proportional to the displacement from the equilibrium point, and directed to the equilibrium point, then the body will perform simple harmonic motion\. Writing the force as F\=−kx, Newton's second law becomes<br>
md2xdt2\=−kx\.<br>
This differential equation has the solution<br>
x\(t\)\=Acos⁡ωt\+Bs

Chunk 3 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 45:

ms near a stable mechanical equilibrium\. For example, a pendulum has a stable equilibrium in the vertical position: if motionless there, it will remain there, and if pushed slightly, it will swing back and forth\. Neglecting air resistance and friction in the pivot, the force upon the pendulum is gravity, and Newton's second law becomes d2θdt2\=−gLsin⁡θ,where L is the length of the pendulum and θ is its angle from the vertical\. When the angle θ is small, the sine of θ is nearly equal to θ \(see sma

---

## H07 (A04)

Question:

According to my local documents, how does fine\-tuning differ from RAG?

Claim:

<strong>\| How knowledge is added \| The model’s weights are permanently updated by continued training on a task‑specific dataset\. The new knowledge becomes part of the model itself\. \| The model’s parameters stay unchanged; at inference time it retrieves relevant documents \(e\.g\., from an internal knowledge base\) and conditions its response on that retrieved text\. \|</strong>

Retrieved chunks:

Chunk 1 from fine\_tuning\_overview\.txt, chunk 2:

ability \(e\.g\., code generation in a proprietary language, customer\-service tone\) rather than access to a specific knowledge base\.

When to choose fine\-tuning over RAG:<br>
\- The task is well\-defined and unlikely to change frequently\.<br>
\- The dataset is static and curated\.<br>
\- Inference latency is critical and real\-time retrieval is not acceptable\.

Chunk 2 from fine\_tuning\_overview\.txt, chunk 0:

Fine\-tuning is a process where a pre\-trained large language model is further trained on a smaller, task\-specific dataset to adapt its behavior for a particular use case\.

Unlike RAG, fine\-tuning modifies the model's weights permanently, embedding the new knowledge directly into the model's parameters\.

Key characteristics of fine\-tuning:<br>
\- Best for teaching the model a specific style, tone, or domain\-specific behavior\.<br>
\- Requires a curated, labeled dataset and significant compute \(GPUs\)\.<br>
\- Once

Chunk 3 from rag\_overview\.txt, chunk 1:

AG:<br>
\- Keeps answers grounded in real, verifiable sources\.<br>
\- Allows the model to cite specific documents or URLs\.<br>
\- Reduces hallucination by constraining the answer to retrieved content\.<br>
\- Does not require expensive model retraining when knowledge changes\.<br>
\- Works well with private, internal enterprise data\.

RAG is commonly used in enterprise applications where accuracy, traceability, and up\-to\-date information are more important than raw model creativity\.

---

## H08 (B04)

Question:

According to my physics documents, what is the SI unit of work and how is it defined?

Claim:

<strong>In symbols, 1 J \= 1 N · m, where the newton \(N\) is the SI unit of force and the metre \(m\) is the unit of distance</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_work\_physics\.txt, chunk 5:

k is a scalar quantity, so it has only magnitude and no direction\. Work transfers energy from one place to another, or one form to another\. The SI unit of work is the joule \(J\), the same unit as for energy\.

\=\= Units \=\=<br>
The SI unit of work is the joule \(J\), named after English physicist James Prescott Joule \(1818–1889\)\. According to the International Bureau of Weights and Measures it is defined as "the work done when the point of application of 1 MKS unit of force \[newton\] moves a distance of 1

Chunk 2 from wikipedia\_work\_physics\.txt, chunk 6:

"the work done when the point of application of 1 MKS unit of force \[newton\] moves a distance of 1 metre in the direction of the force\."<br>
The dimensionally equivalent newton\-metre \(N⋅m\) is sometimes used as the measuring unit for work, but this can be confused with the measurement unit of torque\. Usage of N⋅m is discouraged by the SI authority, since it can lead to confusion as to whether the quantity expressed in newton\-metres is a torque measurement, or a measurement of work\.<br>
Another unit for

Chunk 3 from wikipedia\_work\_physics\.txt, chunk 7:

tity expressed in newton\-metres is a torque measurement, or a measurement of work\.<br>
Another unit for work is the foot\-pound, which comes from the English system of measurement\. As the unit name suggests, it is the product of pounds for the unit of force and feet for the unit of displacement\. One joule is approximately equal to 0\.7376 ft\-lbs\.<br>
Non\-SI units of work include the erg, the foot\-pound, the foot\-poundal, the kilowatt hour, the litre\-atmosphere, and the horsepower\-hour\. Due to work having

---

## H09 (B14)

Question:

According to my physics documents, a 2 kg block accelerates at 3 m/s²\. What net force acts on it?

Claim:

<strong>The magnitude of the net force on the block is obtained from Newton’s second law, \\\(F\_\{\\text\{net\}\} \= m \\times a\\\)</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 1:

ibe the relationship between the motion of an object and the forces acting on it\. These laws, which provide the basis for Newtonian mechanics, can be paraphrased as follows:

A body remains at rest, or in motion at a constant speed in a straight line, unless it is acted upon by a force\.<br>
At any instant of time, the net force on a body is equal to the body's acceleration multiplied by its mass or, equivalently, the rate at which the body's momentum is changing with time\.<br>
If two bodies exert forces

Chunk 2 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 0:

Source: Wikipedia, "Newton's laws of motion" \(revision 1383155631, 2026\-11\-01T07:18:58Z\)\. https://en\.wikipedia\.org/w/index\.php?oldid\=1383155631<br>
Licence: CC BY\-SA 4\.0 \(https://creativecommons\.org/licenses/by\-sa/4\.0/\)\. Excerpt: lead section and sections: Prerequisites, Laws, Work and energy\. LaTeX wrappers removed; text otherwise unchanged\.

Newton's laws of motion are three physical laws that describe the relationship between the motion of an object and the forces acting on it\. These laws, which

Chunk 3 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 30:

n the second body\. If the two bodies are isolated from outside influences, the only force upon the first body can be that from the second, and vice versa\. By Newton's third law, these forces have equal magnitude but opposite direction, so they cancel when added, and 𝐩 is constant\. Alternatively, if 𝐩 is known to be constant, it follows that the forces have equal magnitude and opposite direction\.

\=\=\= Candidates for additional laws \=\=\=<br>
Various sources have proposed elevating other ideas used in c

---

## H10 (B16)

Question:

According to my physics documents, a ball is thrown straight up at 19\.6 m/s\. Taking g \= 9\.8 m/s², how high does it rise?

Claim:

<strong>\= \\frac\{384\.16\\ \\text\{m\}\^\{2\}\\\!\\\!/\\\!\\text\{s\}\^\{2\}\}\{19\.6\\ \\text\{m s\}\^\{\-2\}\}</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_equations\_of\_motion\.txt, chunk 13:

one can calculate how high the ball will travel before it begins to fall\. The acceleration is local acceleration of gravity g\. While these quantities appear to be scalars, the direction of displacement, speed and acceleration is important\. They could in fact be considered as unidirectional vectors\. Choosing s to measure up from the ground, the acceleration a must be in fact −g, since the force of gravity acts downwards and therefore also the acceleration on the ball due to it\.<br>
At the highest poi

Chunk 2 from wikipedia\_equations\_of\_motion\.txt, chunk 14:

gravity acts downwards and therefore also the acceleration on the ball due to it\.<br>
At the highest point, the ball will be at rest: therefore v \= 0\. Using equation \[4\] in the set above, we have:<br>
s\=v2−u2−2g\.<br>
Substituting and cancelling minus signs gives:<br>
s\=u22g\.

\=\=\=\= Constant circular acceleration \=\=\=\=<br>
The analogues of the above equations can be written for rotation\. Again these axial vectors must all be parallel to the axis of rotation, so only the magnitudes of the vectors are necessary,<br>
ω\=ω0\+αt

Chunk 3 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 36:

's location, which is very nearly the radius of the Earth\. Setting this equal to ma, the body's mass m cancels from both sides of the equation, leaving an acceleration that depends upon G, M, and r, and r can be taken to be constant\. This particular value of acceleration is typically denoted g:<br>
g\=GMr2≈9\.8 m/s2\.<br>
If the body is not released from rest but instead launched upwards and/or horizontally with nonzero velocity, then free fall becomes projectile motion\. When air resistance can be neglecte

---

## H11 (B10)

Question:

According to my physics documents, why do fixed, frictionless constraint forces do no work?

Claim:

<strong>Because work is the dot product \\\(W\=\\int \\mathbf\{F\}\\\!\\cdot d\\mathbf\{r\}\\\), a force that is at right angles to the displacement contributes zero to that integral, so the constraint force does no work</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_work\_physics\.txt, chunk 15:

he constraint is limited to 0, so that the constraint forces do not perform work on the system\.<br>
For a mechanical system, constraint forces eliminate movement in directions that characterize the constraint\. Thus the virtual work done by the forces of constraint is zero, a result which is only true if friction forces are excluded\.<br>
Fixed, frictionless constraint forces do not perform work on the system, as the angle between the motion and the constraint forces is always 90°\. Examples of workless co

Chunk 2 from wikipedia\_work\_physics\.txt, chunk 16:

em, as the angle between the motion and the constraint forces is always 90°\. Examples of workless constraints are: rigid interconnections between particles, sliding motion on a frictionless surface, and rolling contact without slipping\.<br>
For example, in a pulley system like the Atwood machine, the internal forces on the rope and at the supporting pulley do no work on the system\. Therefore, work need only be computed for the gravitational forces acting on the bodies\. Another example is the centrip

Chunk 3 from wikipedia\_work\_physics\.txt, chunk 28:

on's laws can be separated into forces that are applied to the particle and forces imposed by constraints on the movement of the particle\. Remarkably, the work of a constraint force is zero, therefore only the work of the applied forces need be considered in the work–energy principle\.<br>
To see this, consider a particle P that follows the trajectory X\(t\) with a force F acting on it\. Isolate the particle from its environment to expose constraint forces R, then Newton's Law takes the form<br>
𝐅\+𝐑\=m𝐗¨,<br>
wh

---

## H12 (B05)

Question:

According to my physics documents, what is mechanical equilibrium?

Claim:

<strong>\* Stable equilibrium – if the body is displaced slightly from the equilibrium position, the resulting forces tend to restore it to \(or keep it near\) that original position</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 23:

zero, then by Newton's second law, the body does not accelerate, and it is said to be in mechanical equilibrium\. A state of mechanical equilibrium is stable if, when the position of the body is changed slightly, the body remains near that equilibrium\. Otherwise, the equilibrium is unstable\.<br>
A common visual representation of forces acting in concert is the free body diagram, which schematically portrays a body of interest and the forces applied to it by outside influences\. For example, a free bo

Chunk 2 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 43:

axis, and suppose an equilibrium point exists at the position x\=0\. That is, at x\=0, the net force upon the body is the zero vector, and by Newton's second law, the body will not accelerate\. If the force upon the body is proportional to the displacement from the equilibrium point, and directed to the equilibrium point, then the body will perform simple harmonic motion\. Writing the force as F\=−kx, Newton's second law becomes<br>
md2xdt2\=−kx\.<br>
This differential equation has the solution<br>
x\(t\)\=Acos⁡ωt\+Bs

Chunk 3 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 45:

ms near a stable mechanical equilibrium\. For example, a pendulum has a stable equilibrium in the vertical position: if motionless there, it will remain there, and if pushed slightly, it will swing back and forth\. Neglecting air resistance and friction in the pivot, the force upon the pendulum is gravity, and Newton's second law becomes d2θdt2\=−gLsin⁡θ,where L is the length of the pendulum and θ is its angle from the vertical\. When the angle θ is small, the sine of θ is nearly equal to θ \(see sma

---

## H13 (B12)

Question:

According to my physics documents, for a book resting on a table, why is the table's support force not the 'reaction' to Earth's gravity on the book?

Claim:

<strong>By the same principle, those two forces are action and reaction with each other, not with the gravitational force</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 28:

down upon the book\. The "reaction" to that "action" is not the support force from the table holding up the book, but the gravitational pull of the book acting on the Earth\.<br>
Newton's third law relates to a more fundamental principle, the conservation of momentum\. The latter remains true even in cases where Newton's statement does not, for instance when force fields as well as material bodies carry momentum \(e\.g\., in electromagnetism\), and when momentum is defined properly, in quantum mechanics as

Chunk 2 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 27:

xerts a force on a second body, the second body is also exerting a force on the first body, of equal magnitude in the opposite direction\. Overly brief paraphrases of the third law, like "action equals reaction" might have caused confusion among generations of students: the "action" and "reaction" apply to different bodies\. For example, consider a book at rest on a table\. The Earth's gravity pulls down upon the book\. The "reaction" to that "action" is not the support force from the table holding

Chunk 3 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 35:

r all bodies, independently of their mass\. This follows from combining Newton's second law of motion with his law of universal gravitation\. The latter states that the magnitude of the gravitational force from the Earth upon the body is<br>
F\=GMmr2,<br>
where m is the mass of the falling body, M is the mass of the Earth, G is Newton's constant, and r is the distance from the center of the Earth to the body's location, which is very nearly the radius of the Earth\. Setting this equal to ma, the body's mass

---

## H14 (A05)

Question:

According to my local documents, when should I choose fine\-tuning over RAG, and when is RAG the better choice?

Claim:

<strong>\- Fine‑tuning is preferable when the problem is static, you have a well‑curated dataset, and low inference latency is essential</strong>

Retrieved chunks:

Chunk 1 from rag\_overview\.txt, chunk 0:

Retrieval\-Augmented Generation \(RAG\) is a technique that enhances large language models \(LLMs\) by retrieving relevant information from an external knowledge base before generating a response\.

Instead of relying solely on what the model learned during training, RAG dynamically pulls in up\-to\-date, domain\-specific documents at query time and provides them as context to the LLM\.

Key advantages of RAG:<br>
\- Keeps answers grounded in real, verifiable sources\.<br>
\- Allows the model to cite specific docume

Chunk 2 from fine\_tuning\_overview\.txt, chunk 2:

ability \(e\.g\., code generation in a proprietary language, customer\-service tone\) rather than access to a specific knowledge base\.

When to choose fine\-tuning over RAG:<br>
\- The task is well\-defined and unlikely to change frequently\.<br>
\- The dataset is static and curated\.<br>
\- Inference latency is critical and real\-time retrieval is not acceptable\.

Chunk 3 from fine\_tuning\_overview\.txt, chunk 0:

Fine\-tuning is a process where a pre\-trained large language model is further trained on a smaller, task\-specific dataset to adapt its behavior for a particular use case\.

Unlike RAG, fine\-tuning modifies the model's weights permanently, embedding the new knowledge directly into the model's parameters\.

Key characteristics of fine\-tuning:<br>
\- Best for teaching the model a specific style, tone, or domain\-specific behavior\.<br>
\- Requires a curated, labeled dataset and significant compute \(GPUs\)\.<br>
\- Once

---

## H15 (B11)

Question:

According to my physics documents, why does the magnetic force on a charged particle do no work?

Claim:

<strong>For a particle of charge \\\(q\\\) moving with velocity \\\(\\mathbf v\\\) in a magnetic field \\\(\\mathbf B\\\), the magnetic part of the Lorentz force is</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_work\_physics\.txt, chunk 18:

particle is F \= qv × B, where q is the charge, v is the velocity of the particle, and B is the magnetic field\. The result of a cross product is always perpendicular to both of the original vectors, so F ⊥ v\. The dot product of two perpendicular vectors is always zero, so the work W \= F ⋅ v \= 0, and the magnetic force does not do work\. It can change the direction of motion but never change the speed\.

\=\= Work–energy principle \=\=<br>
The principle of work and kinetic energy \(also known as the work–ene

Chunk 2 from wikipedia\_work\_physics\.txt, chunk 17:

d only be computed for the gravitational forces acting on the bodies\. Another example is the centripetal force exerted inwards by a string on a ball in uniform circular motion sideways constrains the ball to circular motion restricting its movement away from the centre of the circle\. This force does zero work because it is perpendicular to the velocity of the ball\.<br>
The magnetic force on a charged particle is F \= qv × B, where q is the charge, v is the velocity of the particle, and B is the magne

Chunk 3 from wikipedia\_work\_physics\.txt, chunk 25:

net force F is not constant in magnitude, but is constant in direction, and parallel to the velocity of the particle, the work must be integrated along the path of the particle:<br>
W\=∫t1t2𝐅⋅𝐯dt\=∫t1t2Fvdt\=∫t1t2mavdt\=m∫t1t2vdvdtdt\=m∫v1v2vdv\=12m\(v22−v12\)\.

\=\=\= General derivation of the work–energy principle for a particle \=\=\=<br>
For any net force acting on a particle moving along any curvilinear path, it can be demonstrated that its work equals the change in the kinetic energy of the particle by a simpl

---

## H16 (A03)

Question:

According to my local documents, what does fine\-tuning require in terms of data and compute?

Claim:

<strong>\- “Requires a curated, labeled dataset and significant compute \(GPUs\)\.”</strong>

Retrieved chunks:

Chunk 1 from fine\_tuning\_overview\.txt, chunk 1:

ain\-specific behavior\.<br>
\- Requires a curated, labeled dataset and significant compute \(GPUs\)\.<br>
\- Once trained, the model cannot easily "forget" or update specific facts\.<br>
\- Does not provide source citations — the model answers from parametric memory\.<br>
\- Re\-training is required every time the underlying knowledge needs to change\.

Fine\-tuning is most appropriate when the task requires a specialized capability \(e\.g\., code generation in a proprietary language, customer\-service tone\) rather than access

Chunk 2 from fine\_tuning\_overview\.txt, chunk 0:

Fine\-tuning is a process where a pre\-trained large language model is further trained on a smaller, task\-specific dataset to adapt its behavior for a particular use case\.

Unlike RAG, fine\-tuning modifies the model's weights permanently, embedding the new knowledge directly into the model's parameters\.

Key characteristics of fine\-tuning:<br>
\- Best for teaching the model a specific style, tone, or domain\-specific behavior\.<br>
\- Requires a curated, labeled dataset and significant compute \(GPUs\)\.<br>
\- Once

Chunk 3 from fine\_tuning\_overview\.txt, chunk 2:

ability \(e\.g\., code generation in a proprietary language, customer\-service tone\) rather than access to a specific knowledge base\.

When to choose fine\-tuning over RAG:<br>
\- The task is well\-defined and unlikely to change frequently\.<br>
\- The dataset is static and curated\.<br>
\- Inference latency is critical and real\-time retrieval is not acceptable\.

---

## H17 (B12)

Question:

According to my physics documents, for a book resting on a table, why is the table's support force not the 'reaction' to Earth's gravity on the book?

Claim:

<strong>The Earth pulls the book downward with the gravitational force \\\(F\_\{g\}\=mg\\\)</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 28:

down upon the book\. The "reaction" to that "action" is not the support force from the table holding up the book, but the gravitational pull of the book acting on the Earth\.<br>
Newton's third law relates to a more fundamental principle, the conservation of momentum\. The latter remains true even in cases where Newton's statement does not, for instance when force fields as well as material bodies carry momentum \(e\.g\., in electromagnetism\), and when momentum is defined properly, in quantum mechanics as

Chunk 2 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 27:

xerts a force on a second body, the second body is also exerting a force on the first body, of equal magnitude in the opposite direction\. Overly brief paraphrases of the third law, like "action equals reaction" might have caused confusion among generations of students: the "action" and "reaction" apply to different bodies\. For example, consider a book at rest on a table\. The Earth's gravity pulls down upon the book\. The "reaction" to that "action" is not the support force from the table holding

Chunk 3 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 35:

r all bodies, independently of their mass\. This follows from combining Newton's second law of motion with his law of universal gravitation\. The latter states that the magnitude of the gravitational force from the Earth upon the body is<br>
F\=GMmr2,<br>
where m is the mass of the falling body, M is the mass of the Earth, G is Newton's constant, and r is the distance from the center of the Earth to the body's location, which is very nearly the radius of the Earth\. Setting this equal to ma, the body's mass

---

## H18 (B13)

Question:

According to my physics documents, why does a cannonball launched horizontally off a cliff hit the ground at the same time as one dropped from rest?

Claim:

<strong>With the same vertical distance and the same initial vertical speed, both cannonballs experience the same downward acceleration due to gravity, so they reach the ground in the same amount of time</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 41:

ball's momentum in the downward direction, and its effect is not diminished by horizontal movement\. If the cannonball is launched with a greater initial horizontal velocity, then it will travel farther before it hits the ground, but it will still hit the ground in the same amount of time\. However, if the cannonball is launched with an even larger initial velocity, then the curvature of the Earth becomes significant: the ground itself will curve away from the falling cannonball\. A very fast canno

Chunk 2 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 40:

mass of a body can be calculated from observations of another body orbiting around it\.<br>
Newton's cannonball is a thought experiment that interpolates between projectile motion and uniform circular motion\. A cannonball that is lobbed weakly off the edge of a tall cliff will hit the ground in the same amount of time as if it were dropped from rest, because the force of gravity only affects the cannonball's momentum in the downward direction, and its effect is not diminished by horizontal movement\.

Chunk 3 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 42:

ecomes significant: the ground itself will curve away from the falling cannonball\. A very fast cannonball will fall away from the inertial straight\-line trajectory at the same rate that the Earth curves away beneath it; in other words, it will be in orbit \(imagining that it is not slowed by air resistance or obstacles\)\.

\=\=\=\= Harmonic motion \=\=\=\=

Consider a body of mass m able to move along the x axis, and suppose an equilibrium point exists at the position x\=0\. That is, at x\=0, the net force u

---

## H19 (A04)

Question:

According to my local documents, how does fine\-tuning differ from RAG?

Claim:

<strong>Fine‑tuning and Retrieval‑Augmented Generation \(RAG\) both adapt a large language model to a specific domain, but they do so in fundamentally different ways</strong>

Retrieved chunks:

Chunk 1 from fine\_tuning\_overview\.txt, chunk 2:

ability \(e\.g\., code generation in a proprietary language, customer\-service tone\) rather than access to a specific knowledge base\.

When to choose fine\-tuning over RAG:<br>
\- The task is well\-defined and unlikely to change frequently\.<br>
\- The dataset is static and curated\.<br>
\- Inference latency is critical and real\-time retrieval is not acceptable\.

Chunk 2 from fine\_tuning\_overview\.txt, chunk 0:

Fine\-tuning is a process where a pre\-trained large language model is further trained on a smaller, task\-specific dataset to adapt its behavior for a particular use case\.

Unlike RAG, fine\-tuning modifies the model's weights permanently, embedding the new knowledge directly into the model's parameters\.

Key characteristics of fine\-tuning:<br>
\- Best for teaching the model a specific style, tone, or domain\-specific behavior\.<br>
\- Requires a curated, labeled dataset and significant compute \(GPUs\)\.<br>
\- Once

Chunk 3 from rag\_overview\.txt, chunk 1:

AG:<br>
\- Keeps answers grounded in real, verifiable sources\.<br>
\- Allows the model to cite specific documents or URLs\.<br>
\- Reduces hallucination by constraining the answer to retrieved content\.<br>
\- Does not require expensive model retraining when knowledge changes\.<br>
\- Works well with private, internal enterprise data\.

RAG is commonly used in enterprise applications where accuracy, traceability, and up\-to\-date information are more important than raw model creativity\.

---

## H20 (B12)

Question:

According to my physics documents, for a book resting on a table, why is the table's support force not the 'reaction' to Earth's gravity on the book?

Claim:

<strong>Instead, it is part of a different third‑law pair: the book pushes downward on the table with a force equal in magnitude to the normal force that the table pushes upward on the book</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 28:

down upon the book\. The "reaction" to that "action" is not the support force from the table holding up the book, but the gravitational pull of the book acting on the Earth\.<br>
Newton's third law relates to a more fundamental principle, the conservation of momentum\. The latter remains true even in cases where Newton's statement does not, for instance when force fields as well as material bodies carry momentum \(e\.g\., in electromagnetism\), and when momentum is defined properly, in quantum mechanics as

Chunk 2 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 27:

xerts a force on a second body, the second body is also exerting a force on the first body, of equal magnitude in the opposite direction\. Overly brief paraphrases of the third law, like "action equals reaction" might have caused confusion among generations of students: the "action" and "reaction" apply to different bodies\. For example, consider a book at rest on a table\. The Earth's gravity pulls down upon the book\. The "reaction" to that "action" is not the support force from the table holding

Chunk 3 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 35:

r all bodies, independently of their mass\. This follows from combining Newton's second law of motion with his law of universal gravitation\. The latter states that the magnitude of the gravitational force from the Earth upon the body is<br>
F\=GMmr2,<br>
where m is the mass of the falling body, M is the mass of the Earth, G is Newton's constant, and r is the distance from the center of the Earth to the body's location, which is very nearly the radius of the Earth\. Setting this equal to ma, the body's mass

---

## H21 (B18)

Question:

According to my physics documents, what is the coefficient of kinetic friction between rubber tyres and dry asphalt?

Claim:

<strong>If you have another source \(e\.g\., a textbook, technical report, or web page\) that contains the exact figure, please provide it or let me know to look it up</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_work\_physics\.txt, chunk 35:

of velocity is distance, so<br>
Fx\(d\(t2\)−d\(t1\)\)\=m2v2\(t2\)−m2v2\(t1\)\.<br>
As an example consider a car skidding to a stop, where k is the coefficient of friction and w is the weight of the car\. Then the force along the trajectory is Fx \= −kw\. The velocity v of the car can be determined from the length s of the skid using the work–energy principle,<br>
kws\=w2gv2,orv\=2ksg\.<br>
This formula uses the fact that the mass of the vehicle is m \= w/g\.

\=\=\= Coasting down an inclined surface \(gravity racing\) \=\=\=

Consider th

Chunk 2 from wikipedia\_work\_physics\.txt, chunk 36:

of the vehicle is m \= w/g\.

\=\=\= Coasting down an inclined surface \(gravity racing\) \=\=\=

Consider the case of a vehicle that starts at rest and coasts down an inclined surface \(such as mountain road\), the work–energy principle helps compute the minimum distance that the vehicle travels to reach a velocity V, of say 60 mph \(27 m/s\)\. Rolling resistance and air drag will slow the vehicle down so the actual distance will be greater than if these forces are neglected\.<br>
Let the trajectory of the vehicl

Chunk 3 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 53:

nt of a function called a scalar potential:<br>
𝐅\=−𝜵U\.<br>
This is true for many forces including that of gravity, but not for friction; indeed, almost any problem in a mechanics textbook that does not involve friction can be expressed in this way\. The fact that the force can be written in this way can be understood from the conservation of energy\. Without friction to dissipate a body's energy into heat, the body's energy will trade between potential and \(non\-thermal\) kinetic forms while the total amoun

Chunk 4 from wikipedia\_work\_physics\.txt, chunk 35:

of velocity is distance, so<br>
Fx\(d\(t2\)−d\(t1\)\)\=m2v2\(t2\)−m2v2\(t1\)\.<br>
As an example consider a car skidding to a stop, where k is the coefficient of friction and w is the weight of the car\. Then the force along the trajectory is Fx \= −kw\. The velocity v of the car can be determined from the length s of the skid using the work–energy principle,<br>
kws\=w2gv2,orv\=2ksg\.<br>
This formula uses the fact that the mass of the vehicle is m \= w/g\.

\=\=\= Coasting down an inclined surface \(gravity racing\) \=\=\=

Consider th

Chunk 5 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 53:

nt of a function called a scalar potential:<br>
𝐅\=−𝜵U\.<br>
This is true for many forces including that of gravity, but not for friction; indeed, almost any problem in a mechanics textbook that does not involve friction can be expressed in this way\. The fact that the force can be written in this way can be understood from the conservation of energy\. Without friction to dissipate a body's energy into heat, the body's energy will trade between potential and \(non\-thermal\) kinetic forms while the total amoun

Chunk 6 from wikipedia\_work\_physics\.txt, chunk 36:

of the vehicle is m \= w/g\.

\=\=\= Coasting down an inclined surface \(gravity racing\) \=\=\=

Consider the case of a vehicle that starts at rest and coasts down an inclined surface \(such as mountain road\), the work–energy principle helps compute the minimum distance that the vehicle travels to reach a velocity V, of say 60 mph \(27 m/s\)\. Rolling resistance and air drag will slow the vehicle down so the actual distance will be greater than if these forces are neglected\.<br>
Let the trajectory of the vehicl

---

## H22 (A04)

Question:

According to my local documents, how does fine\-tuning differ from RAG?

Claim:

<strong>\| Aspect \| Fine‑tuning \| Retrieval‑Augmented Generation \(RAG\) \|</strong>

Retrieved chunks:

Chunk 1 from fine\_tuning\_overview\.txt, chunk 2:

ability \(e\.g\., code generation in a proprietary language, customer\-service tone\) rather than access to a specific knowledge base\.

When to choose fine\-tuning over RAG:<br>
\- The task is well\-defined and unlikely to change frequently\.<br>
\- The dataset is static and curated\.<br>
\- Inference latency is critical and real\-time retrieval is not acceptable\.

Chunk 2 from fine\_tuning\_overview\.txt, chunk 0:

Fine\-tuning is a process where a pre\-trained large language model is further trained on a smaller, task\-specific dataset to adapt its behavior for a particular use case\.

Unlike RAG, fine\-tuning modifies the model's weights permanently, embedding the new knowledge directly into the model's parameters\.

Key characteristics of fine\-tuning:<br>
\- Best for teaching the model a specific style, tone, or domain\-specific behavior\.<br>
\- Requires a curated, labeled dataset and significant compute \(GPUs\)\.<br>
\- Once

Chunk 3 from rag\_overview\.txt, chunk 1:

AG:<br>
\- Keeps answers grounded in real, verifiable sources\.<br>
\- Allows the model to cite specific documents or URLs\.<br>
\- Reduces hallucination by constraining the answer to retrieved content\.<br>
\- Does not require expensive model retraining when knowledge changes\.<br>
\- Works well with private, internal enterprise data\.

RAG is commonly used in enterprise applications where accuracy, traceability, and up\-to\-date information are more important than raw model creativity\.

---

## H23 (A04)

Question:

According to my local documents, how does fine\-tuning differ from RAG?

Claim:

<strong>\| Compute cost \| High upfront cost – GPU‑intensive training passes over the dataset\. \| Low training cost – only the retrieval layer \(often a dense‑vector search\) needs to be maintained; most compute is spent on the retrieval step at inference time\. \|</strong>

Retrieved chunks:

Chunk 1 from fine\_tuning\_overview\.txt, chunk 2:

ability \(e\.g\., code generation in a proprietary language, customer\-service tone\) rather than access to a specific knowledge base\.

When to choose fine\-tuning over RAG:<br>
\- The task is well\-defined and unlikely to change frequently\.<br>
\- The dataset is static and curated\.<br>
\- Inference latency is critical and real\-time retrieval is not acceptable\.

Chunk 2 from fine\_tuning\_overview\.txt, chunk 0:

Fine\-tuning is a process where a pre\-trained large language model is further trained on a smaller, task\-specific dataset to adapt its behavior for a particular use case\.

Unlike RAG, fine\-tuning modifies the model's weights permanently, embedding the new knowledge directly into the model's parameters\.

Key characteristics of fine\-tuning:<br>
\- Best for teaching the model a specific style, tone, or domain\-specific behavior\.<br>
\- Requires a curated, labeled dataset and significant compute \(GPUs\)\.<br>
\- Once

Chunk 3 from rag\_overview\.txt, chunk 1:

AG:<br>
\- Keeps answers grounded in real, verifiable sources\.<br>
\- Allows the model to cite specific documents or URLs\.<br>
\- Reduces hallucination by constraining the answer to retrieved content\.<br>
\- Does not require expensive model retraining when knowledge changes\.<br>
\- Works well with private, internal enterprise data\.

RAG is commonly used in enterprise applications where accuracy, traceability, and up\-to\-date information are more important than raw model creativity\.

---

## H24 (B07)

Question:

According to my physics documents, what is a free body diagram?

Claim:

<strong>An example given in the documents is a block resting on an inclined plane, where the free‑body diagram would display the gravitational force, the normal force from the plane, friction, and any tension in a string attached to the block</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 23:

zero, then by Newton's second law, the body does not accelerate, and it is said to be in mechanical equilibrium\. A state of mechanical equilibrium is stable if, when the position of the body is changed slightly, the body remains near that equilibrium\. Otherwise, the equilibrium is unstable\.<br>
A common visual representation of forces acting in concert is the free body diagram, which schematically portrays a body of interest and the forces applied to it by outside influences\. For example, a free bo

Chunk 2 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 30:

n the second body\. If the two bodies are isolated from outside influences, the only force upon the first body can be that from the second, and vice versa\. By Newton's third law, these forces have equal magnitude but opposite direction, so they cancel when added, and 𝐩 is constant\. Alternatively, if 𝐩 is known to be constant, it follows that the forces have equal magnitude and opposite direction\.

\=\=\= Candidates for additional laws \=\=\=<br>
Various sources have proposed elevating other ideas used in c

Chunk 3 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 24:

rtrays a body of interest and the forces applied to it by outside influences\. For example, a free body diagram of a block sitting upon an inclined plane can illustrate the combination of gravitational force, "normal" force, friction, and string tension\.<br>
Newton's second law is sometimes presented as a definition of force, i\.e\., a force is that which exists when an inertial observer sees a body accelerating\. This is sometimes regarded as a potential tautology – acceleration implies force, force im

---

## H25 (A05)

Question:

According to my local documents, when should I choose fine\-tuning over RAG, and when is RAG the better choice?

Claim:

<strong>\| The underlying knowledge \(e\.g\., product specs, policies, news\) changes often and needs to stay up‑to‑date \| RAG \| RAG dynamically pulls the latest relevant documents from an external knowledge base at query time, keeping answers current without retraining the model\. \[LOCAL: rag\_overview\.txt\] \|</strong>

Retrieved chunks:

Chunk 1 from rag\_overview\.txt, chunk 0:

Retrieval\-Augmented Generation \(RAG\) is a technique that enhances large language models \(LLMs\) by retrieving relevant information from an external knowledge base before generating a response\.

Instead of relying solely on what the model learned during training, RAG dynamically pulls in up\-to\-date, domain\-specific documents at query time and provides them as context to the LLM\.

Key advantages of RAG:<br>
\- Keeps answers grounded in real, verifiable sources\.<br>
\- Allows the model to cite specific docume

Chunk 2 from fine\_tuning\_overview\.txt, chunk 2:

ability \(e\.g\., code generation in a proprietary language, customer\-service tone\) rather than access to a specific knowledge base\.

When to choose fine\-tuning over RAG:<br>
\- The task is well\-defined and unlikely to change frequently\.<br>
\- The dataset is static and curated\.<br>
\- Inference latency is critical and real\-time retrieval is not acceptable\.

Chunk 3 from fine\_tuning\_overview\.txt, chunk 0:

Fine\-tuning is a process where a pre\-trained large language model is further trained on a smaller, task\-specific dataset to adapt its behavior for a particular use case\.

Unlike RAG, fine\-tuning modifies the model's weights permanently, embedding the new knowledge directly into the model's parameters\.

Key characteristics of fine\-tuning:<br>
\- Best for teaching the model a specific style, tone, or domain\-specific behavior\.<br>
\- Requires a curated, labeled dataset and significant compute \(GPUs\)\.<br>
\- Once

---

## H26 (A04)

Question:

According to my local documents, how does fine\-tuning differ from RAG?

Claim:

<strong>\| Data requirements \| Needs a curated, labeled dataset that is relatively static\. \| Requires an indexable corpus that can be searched at runtime; the corpus can be updated without retraining the model\. \|</strong>

Retrieved chunks:

Chunk 1 from fine\_tuning\_overview\.txt, chunk 2:

ability \(e\.g\., code generation in a proprietary language, customer\-service tone\) rather than access to a specific knowledge base\.

When to choose fine\-tuning over RAG:<br>
\- The task is well\-defined and unlikely to change frequently\.<br>
\- The dataset is static and curated\.<br>
\- Inference latency is critical and real\-time retrieval is not acceptable\.

Chunk 2 from fine\_tuning\_overview\.txt, chunk 0:

Fine\-tuning is a process where a pre\-trained large language model is further trained on a smaller, task\-specific dataset to adapt its behavior for a particular use case\.

Unlike RAG, fine\-tuning modifies the model's weights permanently, embedding the new knowledge directly into the model's parameters\.

Key characteristics of fine\-tuning:<br>
\- Best for teaching the model a specific style, tone, or domain\-specific behavior\.<br>
\- Requires a curated, labeled dataset and significant compute \(GPUs\)\.<br>
\- Once

Chunk 3 from rag\_overview\.txt, chunk 1:

AG:<br>
\- Keeps answers grounded in real, verifiable sources\.<br>
\- Allows the model to cite specific documents or URLs\.<br>
\- Reduces hallucination by constraining the answer to retrieved content\.<br>
\- Does not require expensive model retraining when knowledge changes\.<br>
\- Works well with private, internal enterprise data\.

RAG is commonly used in enterprise applications where accuracy, traceability, and up\-to\-date information are more important than raw model creativity\.

---

## H27 (B13)

Question:

According to my physics documents, why does a cannonball launched horizontally off a cliff hit the ground at the same time as one dropped from rest?

Claim:

<strong>The documents explain that the horizontal launch does not change how gravity acts on the cannonball</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 41:

ball's momentum in the downward direction, and its effect is not diminished by horizontal movement\. If the cannonball is launched with a greater initial horizontal velocity, then it will travel farther before it hits the ground, but it will still hit the ground in the same amount of time\. However, if the cannonball is launched with an even larger initial velocity, then the curvature of the Earth becomes significant: the ground itself will curve away from the falling cannonball\. A very fast canno

Chunk 2 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 40:

mass of a body can be calculated from observations of another body orbiting around it\.<br>
Newton's cannonball is a thought experiment that interpolates between projectile motion and uniform circular motion\. A cannonball that is lobbed weakly off the edge of a tall cliff will hit the ground in the same amount of time as if it were dropped from rest, because the force of gravity only affects the cannonball's momentum in the downward direction, and its effect is not diminished by horizontal movement\.

Chunk 3 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 42:

ecomes significant: the ground itself will curve away from the falling cannonball\. A very fast cannonball will fall away from the inertial straight\-line trajectory at the same rate that the Earth curves away beneath it; in other words, it will be in orbit \(imagining that it is not slowed by air resistance or obstacles\)\.

\=\=\=\= Harmonic motion \=\=\=\=

Consider a body of mass m able to move along the x axis, and suppose an equilibrium point exists at the position x\=0\. That is, at x\=0, the net force u

---

## H28 (B10)

Question:

According to my physics documents, why do fixed, frictionless constraint forces do no work?

Claim:

<strong>\| Frictionless \(no tangential component\) \| Only a normal \(perpendicular\) reaction can be exerted \| \\\(\\mathbf\{R\}\\cdot d\\mathbf\{r\}\=0\\\) \|</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_work\_physics\.txt, chunk 15:

he constraint is limited to 0, so that the constraint forces do not perform work on the system\.<br>
For a mechanical system, constraint forces eliminate movement in directions that characterize the constraint\. Thus the virtual work done by the forces of constraint is zero, a result which is only true if friction forces are excluded\.<br>
Fixed, frictionless constraint forces do not perform work on the system, as the angle between the motion and the constraint forces is always 90°\. Examples of workless co

Chunk 2 from wikipedia\_work\_physics\.txt, chunk 16:

em, as the angle between the motion and the constraint forces is always 90°\. Examples of workless constraints are: rigid interconnections between particles, sliding motion on a frictionless surface, and rolling contact without slipping\.<br>
For example, in a pulley system like the Atwood machine, the internal forces on the rope and at the supporting pulley do no work on the system\. Therefore, work need only be computed for the gravitational forces acting on the bodies\. Another example is the centrip

Chunk 3 from wikipedia\_work\_physics\.txt, chunk 28:

on's laws can be separated into forces that are applied to the particle and forces imposed by constraints on the movement of the particle\. Remarkably, the work of a constraint force is zero, therefore only the work of the applied forces need be considered in the work–energy principle\.<br>
To see this, consider a particle P that follows the trajectory X\(t\) with a force F acting on it\. Isolate the particle from its environment to expose constraint forces R, then Newton's Law takes the form<br>
𝐅\+𝐑\=m𝐗¨,<br>
wh

---

## H29 (B09)

Question:

According to my physics documents, why do all bodies in free fall have the same acceleration regardless of their mass?

Claim:

<strong>The factor \\\(m\\\) appears on both sides and cancels, leaving an acceleration that depends only on the Earth’s mass and radius \(i\.e\., on the constant \\\(g\\\)\)</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 34:

\.

\=\=\=\= Uniformly accelerated motion \=\=\=\=

If a body falls from rest near the surface of the Earth, then in the absence of air resistance, it will accelerate at a constant rate\. This is known as free fall\. The speed attained during free fall is proportional to the elapsed time, and the distance traveled is proportional to the square of the elapsed time\. Importantly, the acceleration is the same for all bodies, independently of their mass\. This follows from combining Newton's second law of motion

Chunk 2 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 36:

's location, which is very nearly the radius of the Earth\. Setting this equal to ma, the body's mass m cancels from both sides of the equation, leaving an acceleration that depends upon G, M, and r, and r can be taken to be constant\. This particular value of acceleration is typically denoted g:<br>
g\=GMr2≈9\.8 m/s2\.<br>
If the body is not released from rest but instead launched upwards and/or horizontally with nonzero velocity, then free fall becomes projectile motion\. When air resistance can be neglecte

Chunk 3 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 37:

with nonzero velocity, then free fall becomes projectile motion\. When air resistance can be neglected, projectiles follow parabola\-shaped trajectories, because gravity affects the body's vertical motion and not its horizontal\. At the peak of the projectile's trajectory, its vertical velocity is zero, but its acceleration is g downwards, as it is at all times\. Setting the wrong vector equal to zero is a common confusion among physics students\.

\=\=\=\= Uniform circular motion \=\=\=\=

When a body is in

---

## H30 (B04)

Question:

According to my physics documents, what is the SI unit of work and how is it defined?

Claim:

<strong>&gt; “the work done when the point of application of 1 MKS unit of force \(newton\) moves a distance of 1 metre in the direction of the force\.”</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_work\_physics\.txt, chunk 5:

k is a scalar quantity, so it has only magnitude and no direction\. Work transfers energy from one place to another, or one form to another\. The SI unit of work is the joule \(J\), the same unit as for energy\.

\=\= Units \=\=<br>
The SI unit of work is the joule \(J\), named after English physicist James Prescott Joule \(1818–1889\)\. According to the International Bureau of Weights and Measures it is defined as "the work done when the point of application of 1 MKS unit of force \[newton\] moves a distance of 1

Chunk 2 from wikipedia\_work\_physics\.txt, chunk 6:

"the work done when the point of application of 1 MKS unit of force \[newton\] moves a distance of 1 metre in the direction of the force\."<br>
The dimensionally equivalent newton\-metre \(N⋅m\) is sometimes used as the measuring unit for work, but this can be confused with the measurement unit of torque\. Usage of N⋅m is discouraged by the SI authority, since it can lead to confusion as to whether the quantity expressed in newton\-metres is a torque measurement, or a measurement of work\.<br>
Another unit for

Chunk 3 from wikipedia\_work\_physics\.txt, chunk 7:

tity expressed in newton\-metres is a torque measurement, or a measurement of work\.<br>
Another unit for work is the foot\-pound, which comes from the English system of measurement\. As the unit name suggests, it is the product of pounds for the unit of force and feet for the unit of displacement\. One joule is approximately equal to 0\.7376 ft\-lbs\.<br>
Non\-SI units of work include the erg, the foot\-pound, the foot\-poundal, the kilowatt hour, the litre\-atmosphere, and the horsepower\-hour\. Due to work having

---

## H31 (B11)

Question:

According to my physics documents, why does the magnetic force on a charged particle do no work?

Claim:

<strong>Since \\\(\\mathbf F\_\{\\text\{mag\}\} \\cdot \\mathbf v \= 0\\\) at every instant, the integrand is zero and the total work done by the magnetic force is zero, regardless of the particle’s path</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_work\_physics\.txt, chunk 18:

particle is F \= qv × B, where q is the charge, v is the velocity of the particle, and B is the magnetic field\. The result of a cross product is always perpendicular to both of the original vectors, so F ⊥ v\. The dot product of two perpendicular vectors is always zero, so the work W \= F ⋅ v \= 0, and the magnetic force does not do work\. It can change the direction of motion but never change the speed\.

\=\= Work–energy principle \=\=<br>
The principle of work and kinetic energy \(also known as the work–ene

Chunk 2 from wikipedia\_work\_physics\.txt, chunk 17:

d only be computed for the gravitational forces acting on the bodies\. Another example is the centripetal force exerted inwards by a string on a ball in uniform circular motion sideways constrains the ball to circular motion restricting its movement away from the centre of the circle\. This force does zero work because it is perpendicular to the velocity of the ball\.<br>
The magnetic force on a charged particle is F \= qv × B, where q is the charge, v is the velocity of the particle, and B is the magne

Chunk 3 from wikipedia\_work\_physics\.txt, chunk 25:

net force F is not constant in magnitude, but is constant in direction, and parallel to the velocity of the particle, the work must be integrated along the path of the particle:<br>
W\=∫t1t2𝐅⋅𝐯dt\=∫t1t2Fvdt\=∫t1t2mavdt\=m∫t1t2vdvdtdt\=m∫v1v2vdv\=12m\(v22−v12\)\.

\=\=\= General derivation of the work–energy principle for a particle \=\=\=<br>
For any net force acting on a particle moving along any curvilinear path, it can be demonstrated that its work equals the change in the kinetic energy of the particle by a simpl

---

## H32 (B17)

Question:

According to my physics documents, a car starts from rest and accelerates uniformly at 2 m/s² for 5 s\. What is its final speed and how far does it travel?

Claim:

<strong>\\\[<br>
v \= u \+ a t \= 0 \+ \(2\\ \\text\{m/s\}\^2\)\(5\\ \\text\{s\}\) \= 10\\ \\text\{m/s\}<br>
\\\]</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_work\_physics\.txt, chunk 40:

refore, the distance s in feet down a 6% grade to reach the velocity V is at least<br>
s\=Δz0\.06\=8\.3V2g,ors\=8\.388232\.2≈2000ft\.<br>
This formula uses the fact that the weight of the vehicle is w \= mg\.

Chunk 2 from wikipedia\_work\_physics\.txt, chunk 36:

of the vehicle is m \= w/g\.

\=\=\= Coasting down an inclined surface \(gravity racing\) \=\=\=

Consider the case of a vehicle that starts at rest and coasts down an inclined surface \(such as mountain road\), the work–energy principle helps compute the minimum distance that the vehicle travels to reach a velocity V, of say 60 mph \(27 m/s\)\. Rolling resistance and air drag will slow the vehicle down so the actual distance will be greater than if these forces are neglected\.<br>
Let the trajectory of the vehicl

Chunk 3 from wikipedia\_equations\_of\_motion\.txt, chunk 10:

variables\. There u replaces v0 and s replaces r \- r0\. They are often referred to as the SUVAT equations, where "SUVAT" is an acronym from the variables: s \= displacement, u \= initial velocity, v \= final velocity, a \= acceleration, t \= time\. In these variables, the equations of motion would be written<br>
v\=u\+at\[1\]s\=ut\+12at2\[2\]s\=12\(u\+v\)t\[3\]v2\=u2\+2as\[4\]s\=vt−12at2\[5\]

\=\=\=\= Constant linear acceleration in any direction \=\=\=\=

The initial position, initial velocity, and acceleration vectors need not be co

---

## H33 (B07)

Question:

According to my physics documents, what is a free body diagram?

Claim:

<strong>A free‑body diagram \(FBD\) is a simple, schematic drawing that shows a single object \(the “body”\) isolated from its surroundings and all of the external forces that act on it</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 23:

zero, then by Newton's second law, the body does not accelerate, and it is said to be in mechanical equilibrium\. A state of mechanical equilibrium is stable if, when the position of the body is changed slightly, the body remains near that equilibrium\. Otherwise, the equilibrium is unstable\.<br>
A common visual representation of forces acting in concert is the free body diagram, which schematically portrays a body of interest and the forces applied to it by outside influences\. For example, a free bo

Chunk 2 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 30:

n the second body\. If the two bodies are isolated from outside influences, the only force upon the first body can be that from the second, and vice versa\. By Newton's third law, these forces have equal magnitude but opposite direction, so they cancel when added, and 𝐩 is constant\. Alternatively, if 𝐩 is known to be constant, it follows that the forces have equal magnitude and opposite direction\.

\=\=\= Candidates for additional laws \=\=\=<br>
Various sources have proposed elevating other ideas used in c

Chunk 3 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 24:

rtrays a body of interest and the forces applied to it by outside influences\. For example, a free body diagram of a block sitting upon an inclined plane can illustrate the combination of gravitational force, "normal" force, friction, and string tension\.<br>
Newton's second law is sometimes presented as a definition of force, i\.e\., a force is that which exists when an inertial observer sees a body accelerating\. This is sometimes regarded as a potential tautology – acceleration implies force, force im

---

## H34 (B20)

Question:

According to my physics documents, what is the escape velocity from the surface of the Earth?

Claim:

<strong>Consequently, I cannot provide the escape‑velocity figure from the supplied documents alone</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 36:

's location, which is very nearly the radius of the Earth\. Setting this equal to ma, the body's mass m cancels from both sides of the equation, leaving an acceleration that depends upon G, M, and r, and r can be taken to be constant\. This particular value of acceleration is typically denoted g:<br>
g\=GMr2≈9\.8 m/s2\.<br>
If the body is not released from rest but instead launched upwards and/or horizontally with nonzero velocity, then free fall becomes projectile motion\. When air resistance can be neglecte

Chunk 2 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 42:

ecomes significant: the ground itself will curve away from the falling cannonball\. A very fast cannonball will fall away from the inertial straight\-line trajectory at the same rate that the Earth curves away beneath it; in other words, it will be in orbit \(imagining that it is not slowed by air resistance or obstacles\)\.

\=\=\=\= Harmonic motion \=\=\=\=

Consider a body of mass m able to move along the x axis, and suppose an equilibrium point exists at the position x\=0\. That is, at x\=0, the net force u

Chunk 3 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 34:

\.

\=\=\=\= Uniformly accelerated motion \=\=\=\=

If a body falls from rest near the surface of the Earth, then in the absence of air resistance, it will accelerate at a constant rate\. This is known as free fall\. The speed attained during free fall is proportional to the elapsed time, and the distance traveled is proportional to the square of the elapsed time\. Importantly, the acceleration is the same for all bodies, independently of their mass\. This follows from combining Newton's second law of motion

Chunk 4 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 36:

's location, which is very nearly the radius of the Earth\. Setting this equal to ma, the body's mass m cancels from both sides of the equation, leaving an acceleration that depends upon G, M, and r, and r can be taken to be constant\. This particular value of acceleration is typically denoted g:<br>
g\=GMr2≈9\.8 m/s2\.<br>
If the body is not released from rest but instead launched upwards and/or horizontally with nonzero velocity, then free fall becomes projectile motion\. When air resistance can be neglecte

Chunk 5 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 37:

with nonzero velocity, then free fall becomes projectile motion\. When air resistance can be neglected, projectiles follow parabola\-shaped trajectories, because gravity affects the body's vertical motion and not its horizontal\. At the peak of the projectile's trajectory, its vertical velocity is zero, but its acceleration is g downwards, as it is at all times\. Setting the wrong vector equal to zero is a common confusion among physics students\.

\=\=\=\= Uniform circular motion \=\=\=\=

When a body is in

Chunk 6 from wikipedia\_work\_physics\.txt, chunk 40:

refore, the distance s in feet down a 6% grade to reach the velocity V is at least<br>
s\=Δz0\.06\=8\.3V2g,ors\=8\.388232\.2≈2000ft\.<br>
This formula uses the fact that the weight of the vehicle is w \= mg\.

---

## H35 (A01)

Question:

According to my local documents, what does RAG do before generating a response?

Claim:

<strong>This retrieval step ensures the response is grounded in up‑to‑date, domain‑specific material before generation begins</strong>

Retrieved chunks:

Chunk 1 from rag\_overview\.txt, chunk 0:

Retrieval\-Augmented Generation \(RAG\) is a technique that enhances large language models \(LLMs\) by retrieving relevant information from an external knowledge base before generating a response\.

Instead of relying solely on what the model learned during training, RAG dynamically pulls in up\-to\-date, domain\-specific documents at query time and provides them as context to the LLM\.

Key advantages of RAG:<br>
\- Keeps answers grounded in real, verifiable sources\.<br>
\- Allows the model to cite specific docume

Chunk 2 from rag\_overview\.txt, chunk 1:

AG:<br>
\- Keeps answers grounded in real, verifiable sources\.<br>
\- Allows the model to cite specific documents or URLs\.<br>
\- Reduces hallucination by constraining the answer to retrieved content\.<br>
\- Does not require expensive model retraining when knowledge changes\.<br>
\- Works well with private, internal enterprise data\.

RAG is commonly used in enterprise applications where accuracy, traceability, and up\-to\-date information are more important than raw model creativity\.

Chunk 3 from fine\_tuning\_overview\.txt, chunk 2:

ability \(e\.g\., code generation in a proprietary language, customer\-service tone\) rather than access to a specific knowledge base\.

When to choose fine\-tuning over RAG:<br>
\- The task is well\-defined and unlikely to change frequently\.<br>
\- The dataset is static and curated\.<br>
\- Inference latency is critical and real\-time retrieval is not acceptable\.

---

## H36 (B19)

Question:

According to my physics documents, what is the numerical value of the gravitational constant G?

Claim:

<strong>Consequently, the numerical value of the gravitational constant cannot be extracted from the supplied evidence</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 35:

r all bodies, independently of their mass\. This follows from combining Newton's second law of motion with his law of universal gravitation\. The latter states that the magnitude of the gravitational force from the Earth upon the body is<br>
F\=GMmr2,<br>
where m is the mass of the falling body, M is the mass of the Earth, G is Newton's constant, and r is the distance from the center of the Earth to the body's location, which is very nearly the radius of the Earth\. Setting this equal to ma, the body's mass

Chunk 2 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 36:

's location, which is very nearly the radius of the Earth\. Setting this equal to ma, the body's mass m cancels from both sides of the equation, leaving an acceleration that depends upon G, M, and r, and r can be taken to be constant\. This particular value of acceleration is typically denoted g:<br>
g\=GMr2≈9\.8 m/s2\.<br>
If the body is not released from rest but instead launched upwards and/or horizontally with nonzero velocity, then free fall becomes projectile motion\. When air resistance can be neglecte

Chunk 3 from wikipedia\_equations\_of\_motion\.txt, chunk 9:

g is used\. Note that each of the equations contains four of the five variables, so in this situation it is sufficient to know three out of the five variables to calculate the remaining two\.<br>
In some programs, such as the IGCSE Physics and IB DP Physics programs \(international programs but especially popular in the UK and Europe\), the same formulae would be written with a different set of preferred variables\. There u replaces v0 and s replaces r \- r0\. They are often referred to as the SUVAT equati

Chunk 4 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 35:

r all bodies, independently of their mass\. This follows from combining Newton's second law of motion with his law of universal gravitation\. The latter states that the magnitude of the gravitational force from the Earth upon the body is<br>
F\=GMmr2,<br>
where m is the mass of the falling body, M is the mass of the Earth, G is Newton's constant, and r is the distance from the center of the Earth to the body's location, which is very nearly the radius of the Earth\. Setting this equal to ma, the body's mass

Chunk 5 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 36:

's location, which is very nearly the radius of the Earth\. Setting this equal to ma, the body's mass m cancels from both sides of the equation, leaving an acceleration that depends upon G, M, and r, and r can be taken to be constant\. This particular value of acceleration is typically denoted g:<br>
g\=GMr2≈9\.8 m/s2\.<br>
If the body is not released from rest but instead launched upwards and/or horizontally with nonzero velocity, then free fall becomes projectile motion\. When air resistance can be neglecte

Chunk 6 from wikipedia\_equations\_of\_motion\.txt, chunk 9:

g is used\. Note that each of the equations contains four of the five variables, so in this situation it is sufficient to know three out of the five variables to calculate the remaining two\.<br>
In some programs, such as the IGCSE Physics and IB DP Physics programs \(international programs but especially popular in the UK and Europe\), the same formulae would be written with a different set of preferred variables\. There u replaces v0 and s replaces r \- r0\. They are often referred to as the SUVAT equati

---

## H37 (B09)

Question:

According to my physics documents, why do all bodies in free fall have the same acceleration regardless of their mass?

Claim:

<strong>Mass cancels out</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 34:

\.

\=\=\=\= Uniformly accelerated motion \=\=\=\=

If a body falls from rest near the surface of the Earth, then in the absence of air resistance, it will accelerate at a constant rate\. This is known as free fall\. The speed attained during free fall is proportional to the elapsed time, and the distance traveled is proportional to the square of the elapsed time\. Importantly, the acceleration is the same for all bodies, independently of their mass\. This follows from combining Newton's second law of motion

Chunk 2 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 36:

's location, which is very nearly the radius of the Earth\. Setting this equal to ma, the body's mass m cancels from both sides of the equation, leaving an acceleration that depends upon G, M, and r, and r can be taken to be constant\. This particular value of acceleration is typically denoted g:<br>
g\=GMr2≈9\.8 m/s2\.<br>
If the body is not released from rest but instead launched upwards and/or horizontally with nonzero velocity, then free fall becomes projectile motion\. When air resistance can be neglecte

Chunk 3 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 37:

with nonzero velocity, then free fall becomes projectile motion\. When air resistance can be neglected, projectiles follow parabola\-shaped trajectories, because gravity affects the body's vertical motion and not its horizontal\. At the peak of the projectile's trajectory, its vertical velocity is zero, but its acceleration is g downwards, as it is at all times\. Setting the wrong vector equal to zero is a common confusion among physics students\.

\=\=\=\= Uniform circular motion \=\=\=\=

When a body is in

---

## H38 (B16)

Question:

According to my physics documents, a ball is thrown straight up at 19\.6 m/s\. Taking g \= 9\.8 m/s², how high does it rise?

Claim:

<strong>The maximum height a projectile reaches when it is thrown straight upward is given by the kinematic relation \(at the highest point the final speed \\\(v\=0\\\)\)</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_equations\_of\_motion\.txt, chunk 13:

one can calculate how high the ball will travel before it begins to fall\. The acceleration is local acceleration of gravity g\. While these quantities appear to be scalars, the direction of displacement, speed and acceleration is important\. They could in fact be considered as unidirectional vectors\. Choosing s to measure up from the ground, the acceleration a must be in fact −g, since the force of gravity acts downwards and therefore also the acceleration on the ball due to it\.<br>
At the highest poi

Chunk 2 from wikipedia\_equations\_of\_motion\.txt, chunk 14:

gravity acts downwards and therefore also the acceleration on the ball due to it\.<br>
At the highest point, the ball will be at rest: therefore v \= 0\. Using equation \[4\] in the set above, we have:<br>
s\=v2−u2−2g\.<br>
Substituting and cancelling minus signs gives:<br>
s\=u22g\.

\=\=\=\= Constant circular acceleration \=\=\=\=<br>
The analogues of the above equations can be written for rotation\. Again these axial vectors must all be parallel to the axis of rotation, so only the magnitudes of the vectors are necessary,<br>
ω\=ω0\+αt

Chunk 3 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 36:

's location, which is very nearly the radius of the Earth\. Setting this equal to ma, the body's mass m cancels from both sides of the equation, leaving an acceleration that depends upon G, M, and r, and r can be taken to be constant\. This particular value of acceleration is typically denoted g:<br>
g\=GMr2≈9\.8 m/s2\.<br>
If the body is not released from rest but instead launched upwards and/or horizontally with nonzero velocity, then free fall becomes projectile motion\. When air resistance can be neglecte

---

## H39 (B07)

Question:

According to my physics documents, what is a free body diagram?

Claim:

<strong>The purpose of an FBD is to make the set of forces acting on the object clear so that Newton’s laws, especially the second law \(\\\(\\sum \\mathbf\{F\}\=m\\mathbf\{a\}\\\)\), can be applied</strong>

Retrieved chunks:

Chunk 1 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 23:

zero, then by Newton's second law, the body does not accelerate, and it is said to be in mechanical equilibrium\. A state of mechanical equilibrium is stable if, when the position of the body is changed slightly, the body remains near that equilibrium\. Otherwise, the equilibrium is unstable\.<br>
A common visual representation of forces acting in concert is the free body diagram, which schematically portrays a body of interest and the forces applied to it by outside influences\. For example, a free bo

Chunk 2 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 30:

n the second body\. If the two bodies are isolated from outside influences, the only force upon the first body can be that from the second, and vice versa\. By Newton's third law, these forces have equal magnitude but opposite direction, so they cancel when added, and 𝐩 is constant\. Alternatively, if 𝐩 is known to be constant, it follows that the forces have equal magnitude and opposite direction\.

\=\=\= Candidates for additional laws \=\=\=<br>
Various sources have proposed elevating other ideas used in c

Chunk 3 from wikipedia\_newtons\_laws\_of\_motion\.txt, chunk 24:

rtrays a body of interest and the forces applied to it by outside influences\. For example, a free body diagram of a block sitting upon an inclined plane can illustrate the combination of gravitational force, "normal" force, friction, and string tension\.<br>
Newton's second law is sometimes presented as a definition of force, i\.e\., a force is that which exists when an inertial observer sees a body accelerating\. This is sometimes regarded as a potential tautology – acceleration implies force, force im

---

## H40 (A05)

Question:

According to my local documents, when should I choose fine\-tuning over RAG, and when is RAG the better choice?

Claim:

<strong>\- RAG is preferable when the knowledge base changes frequently or when you need to produce responses that are explicitly grounded in, and can cite, external documents</strong>

Retrieved chunks:

Chunk 1 from rag\_overview\.txt, chunk 0:

Retrieval\-Augmented Generation \(RAG\) is a technique that enhances large language models \(LLMs\) by retrieving relevant information from an external knowledge base before generating a response\.

Instead of relying solely on what the model learned during training, RAG dynamically pulls in up\-to\-date, domain\-specific documents at query time and provides them as context to the LLM\.

Key advantages of RAG:<br>
\- Keeps answers grounded in real, verifiable sources\.<br>
\- Allows the model to cite specific docume

Chunk 2 from fine\_tuning\_overview\.txt, chunk 2:

ability \(e\.g\., code generation in a proprietary language, customer\-service tone\) rather than access to a specific knowledge base\.

When to choose fine\-tuning over RAG:<br>
\- The task is well\-defined and unlikely to change frequently\.<br>
\- The dataset is static and curated\.<br>
\- Inference latency is critical and real\-time retrieval is not acceptable\.

Chunk 3 from fine\_tuning\_overview\.txt, chunk 0:

Fine\-tuning is a process where a pre\-trained large language model is further trained on a smaller, task\-specific dataset to adapt its behavior for a particular use case\.

Unlike RAG, fine\-tuning modifies the model's weights permanently, embedding the new knowledge directly into the model's parameters\.

Key characteristics of fine\-tuning:<br>
\- Best for teaching the model a specific style, tone, or domain\-specific behavior\.<br>
\- Requires a curated, labeled dataset and significant compute \(GPUs\)\.<br>
\- Once
