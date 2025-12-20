<#import "template.ftl" as layout>

<@layout.registrationLayout displayInfo=false displayMessage=true; section>
  <#if section == "form">

    <h1>Login</h1>
    <p>Sign in to your account</p>

    <form action="${url.loginAction}" method="post">
      <input type="email" name="username" placeholder="Username or email" />
      <input type="password" name="password" placeholder="Password" />

      <div class="checkbox-container">
        <input type="checkbox" name="rememberMe" id="rememberMe" />
        <label for="rememberMe">Remember me</label>
      </div>

      <button type="submit">Sign in</button>

      <p class="register-text">
        Don't have an account? <a href="${url.registrationUrl}">Register</a>
      </p>
    </form>

  </#if>
</@layout.registrationLayout>