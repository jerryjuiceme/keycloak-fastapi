<#import "template.ftl" as layout>
<@layout.registrationLayout; section>
    <#if section = "header">
        Join <span>Hype Notes</span>
    <#elseif section = "form">
        <form id="kc-register-form" action="${url.registrationAction}" method="post">
            <div class="form-group">
                <label for="firstName">First Name</label>
                <input type="text" id="firstName" class="form-control" name="firstName" value="${(register.formData.firstName!'')}" />
            </div>

            <div class="form-group">
                <label for="lastName">Last Name</label>
                <input type="text" id="lastName" class="form-control" name="lastName" value="${(register.formData.lastName!'')}" />
            </div>

            <div class="form-group">
                <label for="email">Email</label>
                <input type="text" id="email" class="form-control" name="email" value="${(register.formData.email!'')}" />
            </div>

            <#if !realm.registrationEmailAsUsername>
                <div class="form-group">
                    <label for="username">Username</label>
                    <input type="text" id="username" class="form-control" name="username" value="${(register.formData.username!'')}" />
                </div>
            </#if>

            <div class="form-group">
                <label for="password">Password</label>
                <input type="password" id="password" class="form-control" name="password" autocomplete="new-password" />
            </div>

            <div class="form-group">
                <label for="password-confirm">Confirm Password</label>
                <input type="password" id="password-confirm" class="form-control" name="password-confirm" />
            </div>

            <div class="form-group">
                <input class="btn btn-primary btn-block btn-lg" type="submit" value="Register"/>
            </div>
            
            <div class="text-center">
                <a href="${url.loginUrl}">« Back to Login</a>
            </div>
        </form>
    </#if>
</@layout.registrationLayout>