<#import "template.ftl" as layout>

<@layout.registrationLayout displayMessage=false displayInfo=false>
  <div style="text-align:center;margin-bottom:20px">
    <h1 style="color:#e5e7eb;font-size:28px">Create account</h1>
    <p style="color:#94a3b8">Fast & secure registration</p>
  </div>

  <form action="${url.registrationAction}" method="post">

    <input name="username" type="text" placeholder="Username" required />
    <input name="email" type="email" placeholder="Email" required />
    <input name="password" type="password" placeholder="Password" required />
    <input name="password-confirm" type="password" placeholder="Confirm password" required />

    <button type="submit">Create account</button>

    <p style="text-align:center;margin-top:16px;color:#e5e7eb">
      Already have an account? <a href="${url.loginUrl}" style="color:#38bdf8;text-decoration:none">Sign in</a>
    </p>

  </form>
</@layout.registrationLayout>
